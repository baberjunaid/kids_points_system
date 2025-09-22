from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import csv
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# CSV file paths
USERS_FILE = 'users.csv'
POINTS_FILE = 'points.csv'

def init_csv_files():
    # Initialize users.csv
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'username', 'password_hash', 'is_parent', 
                           'weekly_points', 'current_points', 'total_tv_time', 'total_mobile_time', 'display_pic'])
            # Create default parent account
            writer.writerow([1, 'parent', generate_password_hash('admin123'), 
                           True, 0, 0, 0, 0, 'static/uploads/default_parent.png'])
        print("Created users.csv with default parent account: username='parent', password='admin123'")
    
    # Initialize points.csv
    if not os.path.exists(POINTS_FILE):
        with open(POINTS_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'user_id', 'points', 'reason', 'image_path', 
                           'timestamp', 'created_by', 'transaction_type'])
        print("Created points.csv")

def get_users():
    users = []
    try:
        with open(USERS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                row['id'] = int(row['id'])
                row['is_parent'] = row['is_parent'] == 'True'
                row['weekly_points'] = int(row['weekly_points'])
                row['current_points'] = int(row['current_points'])
                row['total_tv_time'] = int(row['total_tv_time'])
                row['total_mobile_time'] = int(row['total_mobile_time'])
                # Set default display pic if not present
                if 'display_pic' not in row or not row['display_pic']:
                    row['display_pic'] = 'static/uploads/default_user.png'
                users.append(row)
    except:
        pass
    return users

def save_users(users):
    with open(USERS_FILE, 'w', newline='') as f:
        if users:
            writer = csv.DictWriter(f, fieldnames=users[0].keys())
            writer.writeheader()
            writer.writerows(users)

def get_points():
    points = []
    try:
        with open(POINTS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                row['id'] = int(row['id'])
                row['user_id'] = int(row['user_id'])
                row['points'] = int(row['points'])
                row['created_by'] = int(row['created_by'])
                points.append(row)
    except:
        pass
    return points

def save_points(points):
    with open(POINTS_FILE, 'w', newline='') as f:
        if points:
            writer = csv.DictWriter(f, fieldnames=points[0].keys())
            writer.writeheader()
            writer.writerows(points)

def get_user_by_username(username):
    users = get_users()
    for user in users:
        if user['username'] == username:
            return user
    return None

def get_user_by_id(user_id):
    users = get_users()
    for user in users:
        if user['id'] == user_id:
            return user
    return None

@app.route('/')
def index():
    if 'user_id' in session:
        user = get_user_by_id(session['user_id'])
        if user is not None and user['is_parent']:
            return redirect(url_for('parent_dashboard'))
        else:
            return redirect(url_for('kid_dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = get_user_by_username(username)
        
        if user is not None and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['is_parent'] = user['is_parent']
            session['user_display_pic'] = user.get('display_pic', 'static/uploads/default_avatar.svg')
            return redirect(url_for('index'))
        flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/parent_dashboard')
def parent_dashboard():
    if 'user_id' not in session or not session.get('is_parent'):
        return redirect(url_for('login'))
    
    users = get_users()
    kids = [user for user in users if not user['is_parent']]
    
    return render_template('parent_dashboard.html', kids=kids)

@app.route('/kid_dashboard')
def kid_dashboard():
    if 'user_id' not in session or session.get('is_parent'):
        return redirect(url_for('login'))
    
    points = get_points()
    user_transactions = [p for p in points if p['user_id'] == session['user_id']]
    user_transactions.sort(key=lambda x: x['timestamp'], reverse=True)
    user_transactions = user_transactions[:10]
    
    current_user = get_user_by_id(session['user_id'])
    
    return render_template('kid_dashboard.html', 
                         transactions=user_transactions, 
                         current_user=current_user)

@app.route('/add_points/<int:kid_id>', methods=['POST'])
def add_points(kid_id):
    if 'user_id' not in session or not session.get('is_parent'):
        return jsonify({'error': 'Unauthorized'}), 403
    
    point_value = int(request.form['points'])
    reason = request.form['reason']
    
    # Handle image upload
    image_path = None
    if 'image' in request.files:
        file = request.files['image']
        if file.filename != '':
            filename = secure_filename(file.filename)
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(image_path)
    
    # Add transaction record
    points_list = get_points()
    new_transaction = {
        'id': len(points_list) + 1,
        'user_id': kid_id,
        'points': point_value,
        'reason': reason,
        'image_path': image_path,
        'timestamp': datetime.now().isoformat(),
        'created_by': session['user_id'],
        'transaction_type': 'point_adjustment'
    }
    points_list.append(new_transaction)
    save_points(points_list)
    
    # Update kid's current points
    users = get_users()
    for user in users:
        if user['id'] == kid_id:
            user['current_points'] += point_value
            break
    save_users(users)
    
    kid = get_user_by_id(kid_id)
    flash(f'Added {point_value} points to {kid["username"]}')
    return redirect(url_for('parent_dashboard'))

@app.route('/convert_points', methods=['POST'])
def convert_points():
    if 'user_id' not in session or session.get('is_parent'):
        return jsonify({'error': 'Unauthorized'}), 403
    
    points_to_spend = int(request.form['points'])
    screen_type = request.form['screen_type']  # 'tv' or 'mobile'
    
    current_user = get_user_by_id(session['user_id'])
    if current_user['current_points'] < points_to_spend:
        flash('Not enough points!')
        return redirect(url_for('kid_dashboard'))
    
    # Conversion rate: 1 point = 1 minute of screen time
    minutes_earned = points_to_spend
    
    # Update user points and screen time
    users = get_users()
    for user in users:
        if user['id'] == session['user_id']:
            user['current_points'] -= points_to_spend
            if screen_type == 'tv':
                user['total_tv_time'] += minutes_earned
            else:
                user['total_mobile_time'] += minutes_earned
            break
    save_users(users)
    
    # Record conversion
    points_list = get_points()
    new_conversion = {
        'id': len(points_list) + 1,
        'user_id': session['user_id'],
        'points': -points_to_spend,
        'reason': f'Converted to {minutes_earned} minutes of {screen_type} time',
        'image_path': '',
        'timestamp': datetime.now().isoformat(),
        'created_by': session['user_id'],
        'transaction_type': 'screen_time_conversion'
    }
    points_list.append(new_conversion)
    save_points(points_list)
    
    flash(f'Converted {points_to_spend} points to {minutes_earned} minutes of {screen_type} time!')
    return redirect(url_for('kid_dashboard'))

@app.route('/create_user', methods=['POST'])
def create_user():
    if 'user_id' not in session or not session.get('is_parent'):
        return jsonify({'error': 'Unauthorized'}), 403
    
    username = request.form['username']
    password = request.form['password']
    is_parent = 'is_parent' in request.form
    weekly_points = int(request.form.get('weekly_points', 50))
    
    users = get_users()
    if any(user['username'] == username for user in users):
        flash('Username already exists!')
        return redirect(url_for('parent_dashboard'))
    
    max_id = max([user['id'] for user in users]) if users else 0
    default_pic = 'static/uploads/default_parent.png' if is_parent else 'static/uploads/default_kid.png'
    new_user = {
        'id': max_id + 1,
        'username': username,
        'password_hash': generate_password_hash(password),
        'is_parent': is_parent,
        'weekly_points': weekly_points,
        'current_points': weekly_points if not is_parent else 0,
        'total_tv_time': 0,
        'total_mobile_time': 0,
        'display_pic': default_pic
    }
    
    users.append(new_user)
    save_users(users)
    
    flash(f'User {username} created successfully!')
    return redirect(url_for('parent_dashboard'))

@app.route('/reset_weekly_points')
def reset_weekly_points():
    if 'user_id' not in session or not session.get('is_parent'):
        return jsonify({'error': 'Unauthorized'}), 403
    
    users = get_users()
    for user in users:
        if not user['is_parent']:
            user['current_points'] = user['weekly_points']
            user['total_tv_time'] = 0
            user['total_mobile_time'] = 0
    save_users(users)
    
    flash('Weekly points reset for all kids!')
    return redirect(url_for('parent_dashboard'))

@app.route('/reset_password/<int:user_id>', methods=['POST'])
def reset_password(user_id):
    if 'user_id' not in session or not session.get('is_parent'):
        return jsonify({'error': 'Unauthorized'}), 403
    
    new_password = request.form['new_password']
    
    users = get_users()
    for user in users:
        if user['id'] == user_id:
            user['password_hash'] = generate_password_hash(new_password)
            break
    save_users(users)
    
    target_user = get_user_by_id(user_id)
    flash(f'Password reset for {target_user["username"]}')
    return redirect(url_for('parent_dashboard'))

@app.route('/change_password', methods=['POST'])
def change_password():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 403
    
    current_password = request.form['current_password']
    new_password = request.form['new_password']
    
    current_user = get_user_by_id(session['user_id'])
    
    # Verify current password
    if not check_password_hash(current_user['password_hash'], current_password):
        flash('Current password is incorrect!')
        if session.get('is_parent'):
            return redirect(url_for('parent_dashboard'))
        else:
            return redirect(url_for('kid_dashboard'))
    
    # Update password
    users = get_users()
    for user in users:
        if user['id'] == session['user_id']:
            user['password_hash'] = generate_password_hash(new_password)
            break
    save_users(users)
    
    flash('Password changed successfully!')
    if session.get('is_parent'):
        return redirect(url_for('parent_dashboard'))
    else:
        return redirect(url_for('kid_dashboard'))

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 403
    
    users = get_users()
    
    # Handle profile picture upload
    if 'profile_pic' in request.files:
        file = request.files['profile_pic']
        if file.filename != '':
            # Create filename with user ID to avoid conflicts
            filename = f"profile_{session['user_id']}_{secure_filename(file.filename)}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Update user's display pic
            for user in users:
                if user['id'] == session['user_id']:
                    user['display_pic'] = f"static/uploads/{filename}"
                    break
            
            save_users(users)
            flash('Profile picture updated successfully!')
    
    # Handle password change if provided
    if request.form.get('current_password') and request.form.get('new_password'):
        current_password = request.form['current_password']
        new_password = request.form['new_password']
        
        current_user = get_user_by_id(session['user_id'])
        
        if check_password_hash(current_user['password_hash'], current_password):
            # Update password
            for user in users:
                if user['id'] == session['user_id']:
                    user['password_hash'] = generate_password_hash(new_password)
                    break
            save_users(users)
            flash('Password updated successfully!')
        else:
            flash('Current password is incorrect!')
    
    if session.get('is_parent'):
        return redirect(url_for('parent_dashboard'))
    else:
        return redirect(url_for('kid_dashboard'))

if __name__ == '__main__':
    init_csv_files()
    app.run(debug=True)