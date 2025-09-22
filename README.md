# Kids Point Management System

A Flask-based web application for managing kids' behavior points that can be converted to screen time. Parents can award or deduct points with reasons and images, while kids can convert their earned points to TV or mobile time.

## Features

### 👨‍👩‍👧‍👦 Parent Features
- **Dashboard Overview**: View all kids' current points, screen time usage, and weekly progress
- **Point Management**: Add or remove points with reasons and optional image evidence
- **User Management**: Create new kid accounts with custom weekly point allowances
- **Password Management**: Reset passwords for any child account
- **Weekly Reset**: Reset all kids' points to their weekly allowance
- **Profile Settings**: Upload profile pictures and change passwords

### 👶 Kid Features
- **Personal Dashboard**: View current points, accumulated screen time, and recent transactions
- **Point Conversion**: Convert points to TV or mobile time (1 point = 1 minute)
- **Transaction History**: See recent point awards/deductions with reasons and images
- **Profile Settings**: Upload profile pictures and change passwords
- **Visual Progress**: See weekly allowance and current point status

### 🔧 System Features
- **Secure Authentication**: Password hashing and session management
- **File Management**: Profile picture uploads and transaction image evidence
- **Data Persistence**: CSV-based storage (easily migrable to database)
- **Responsive Design**: Mobile-friendly Bootstrap interface
- **Image Support**: View uploaded images in modal popups

## Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: Bootstrap 5, HTML5, JavaScript
- **Data Storage**: CSV files (users.csv, points.csv)
- **Security**: Werkzeug password hashing
- **File Handling**: Secure file uploads with Pillow

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/kids-point-system.git
   cd kids-point-system
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python3 app.py
   ```

5. **Access the application**
   - Open your browser and go to `http://localhost:5000`
   - Default parent login: `username: parent`, `password: admin123`

## File Structure

```
kids-point-system/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── users.csv             # User data (auto-generated)
├── points.csv            # Transaction data (auto-generated)
├── templates/            # HTML templates
│   ├── base.html         # Base template with navigation
│   ├── login.html        # Login page
│   ├── parent_dashboard.html  # Parent dashboard
│   └── kid_dashboard.html     # Kid dashboard
└── static/               # Static files
    ├── css/              # Custom stylesheets
    ├── js/               # Custom JavaScript
    └── uploads/          # Profile pictures and transaction images
        └── default_avatar.svg  # Default profile picture
```

## Usage Guide

### First Time Setup

1. **Login as Parent**
   - Use default credentials: `parent` / `admin123`
   - Change the default password immediately

2. **Create Kid Accounts**
   - Click "Create New User" on parent dashboard
   - Set username, password, and weekly point allowance
   - Default weekly allowance is 50 points

3. **Set Profile Pictures**
   - Click on profile picture or "Profile Settings"
   - Upload custom profile pictures for personalization

### Daily Usage

**For Parents:**
1. **Award Points**: Click "Add/Remove Points" on kid's card
2. **Add Evidence**: Upload photos showing good/bad behavior
3. **Monitor Progress**: View screen time usage and point balance
4. **Weekly Reset**: Reset all points every week

**For Kids:**
1. **Check Points**: View current point balance on dashboard
2. **Convert Points**: Choose TV or mobile time conversion
3. **Review History**: See why points were awarded or deducted
4. **View Evidence**: Click camera icons to see uploaded images

## Configuration

### Weekly Point Allowance
- Default: 50 points per week
- Customizable per child during account creation
- 1 point = 1 minute of screen time

### File Upload Settings
- Supported formats: JPG, PNG, GIF, SVG
- Profile pictures and transaction evidence
- Files stored in `static/uploads/` directory

### Security Settings
- Session-based authentication
- Password hashing with Werkzeug
- Secure file upload handling
- CSRF protection via Flask sessions

## Database Migration

The system currently uses CSV files for easy setup and portability. To migrate to a database:

1. **Install database dependencies**
   ```bash
   pip install flask-sqlalchemy
   ```

2. **Update database configuration in app.py**
   ```python
   app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///kids_points.db'
   ```

3. **Replace CSV functions with SQLAlchemy models**
   - User model with relationships
   - PointTransaction model
   - Database migrations

## Mobile Development Ready

This application is designed to be mobile-compatible and can be extended to:

- **Progressive Web App (PWA)**: Add manifest file for app-like experience
- **Hybrid Mobile App**: Use Cordova/PhoneGap to wrap in native container
- **Native Android/iOS**: Use existing Flask routes as API endpoints
- **React Native/Flutter**: Frontend mobile framework with Flask backend API

## API Endpoints

The application includes RESTful routes that can be used for mobile app development:

- `POST /login` - User authentication
- `GET /parent_dashboard` - Parent dashboard data
- `GET /kid_dashboard` - Kid dashboard data
- `POST /add_points/<kid_id>` - Add/remove points
- `POST /convert_points` - Convert points to screen time
- `POST /update_profile` - Update profile picture and password
- `POST /create_user` - Create new user account

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support or questions:
- Create an issue on GitHub
- Check the documentation in this README
- Review the code comments for implementation details

## Future Enhancements

- [ ] Database migration (SQLite/PostgreSQL)
- [ ] Email notifications for parents
- [ ] Mobile app development
- [ ] Advanced reporting and analytics
- [ ] Multi-family support
- [ ] Integration with smart home devices
- [ ] Backup and restore functionality
- [ ] Advanced user roles and permissions

## Screenshots

### Parent Dashboard
- View all kids' progress at a glance
- Add/remove points with reasons and images
- Manage user accounts and settings

### Kid Dashboard
- Personal point tracker and screen time converter
- Transaction history with visual evidence
- Profile customization options

---

**Made with ❤️ for families who want to gamify good behavior and manage screen time effectively.**