Vehicle Parking Management System
A multi-user web application built with Flask and SQLite for managing 4-wheeler parking, featuring role-based access control and real-time spot tracking.

Features:

- **er Management**: Registration and login system
- **Admin Dashboard**: Complete parking lot management
- **Parking Spot Management**: Create, edit, and track parking spots
- **Booking System**: Real-time parking spot booking and release
- **Role-based Access**: Separate interfaces for users and administrators
- **Database Integration**: SQLite database with proper models

Project Structure:

```
parking_app_23F3000598/
├── app.py                                   # Main Flask application
├── create_db.py                             # Database initialization script
├── controllers/                             # Route handlers
│   ├── user_controller.py
│   └── admin_controller.py
├── models/                                  # Database models
│   └── models.py
├── templates/                               # HTML templates
│   ├── main_dashboard.html
│   ├── login.html
│   ├── register.html
│   ├── user_dashboard.html
│   ├── admin_dashboard.html
│   └── ... (other templates)
└── instance/                                # Database files
    └── parking.db
```



Technologies Used

- **Backend**: Flask (Python web framework)
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login
- **Frontend**: HTML, CSS
- **Templates**: Jinja2 templating engine

Key Components

Models (`models/models.py`)
- `User`: User authentication and profile management
- `ParkingLot`: Parking lot information and management
- `ParkingSpot`: Individual parking spot details
- `Booking`: Booking records and status tracking

Controllers
- `user_controller.py`: Handles user registration, login, and parking operations
- `admin_controller.py`: Manages admin functions like lot creation and user management

Templates
Complete set of HTML templates for all user interfaces including dashboards, forms, and status displays.

Database Schema

The application uses SQLite with the following main tables:
- Users (id, username, password_hash, role, etc.)
- ParkingLots (id, name, location, total_spots, etc.)
- ParkingSpots (id, lot_id, spot_number, status, etc.)
- Bookings (id, user_id, spot_id, booking_time, release_time, etc.)

Security Features

- Password hashing for user authentication
- Session management with Flask-Login
- Role-based access control
- SQL injection prevention through ORM

Running the Application

The application runs on Flask's development server by default. For production deployment, consider using WSGI servers like Gunicorn or uWSGI.

Project ID: 23F3000598
