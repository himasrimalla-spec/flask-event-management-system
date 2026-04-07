🎫 EventHub — Campus Event Registration & Management System
Flask Web Application | NSRIT

A comprehensive digital platform to eliminate paper forms and manual count-keeping for college fests, workshops, and seminars.

🚀 How to Run (Step by Step)
Step 1: Install Python
Download from python.org.

Important: Check "Add Python to PATH" during installation.

Step 2: Setup Project Folder
Open your terminal (Command Prompt/PowerShell) and navigate to your project folder:

Bash
cd path/to/eventhub
Step 3: Install Required Libraries
Run the following command to install Flask, SQLAlchemy, and QR code tools:

Bash
pip install flask flask_sqlalchemy qrcode pillow
Step 4: Run the Application
Bash
python app.py
Step 5: Open in Browser
Go to: http://127.0.0.1:5000

🔐 Default Admin Account
The system automatically creates a master admin account on the first run:

Email: admin@eventhub.com

Password: admin@123

Note: Organizers are created by the Admin, while Attendees (Students) can register themselves directly through the Signup page on the home screen.

📂 Project Structure
Plaintext
Event_Management/
├── app.py              # Main Flask logic, Routes, and Database Config
├── models.py           # Database Schema (User, Event, Registration)
├── events.db           # SQLite Database (Auto-generated)
├── static/
|   ├──css/style.css
│   ├──qrcodes/        # Folder where ticket QR codes are saved (.png)
└── templates/          # HTML Interface files
    ├──base.html                ##Master layout (Navbar, Footer, and CSS)
    ├── index.html              # Home page (Browse open events)
    ├── login.html              # Secure login for all roles
    ├── register.html           # Attendee signup page
    ├── event_detail.html       # Detailed event info & registration button
    ├── student_dashboard.html  # Attendee's registered events
    ├── organizer_dashboard.html # Event management for organizers
    ├── admin_dashboard.html    # Master control for users and events
    ├── create_event.html       # Organizer's "Add Event" form
    ├── create_organizer.html   # Admin's "Add Organizer" form
    ├── registrants.html        # List of users signed up for an event
    └── my_tickets.html         # User's ticket gallery with QR codes
✨ Included Features
Triple-Role System: Distinct permissions for Admin, Organizer, and Attendee.

Real-time Capacity Control: Automatically prevents overbooking by tracking seats_left.

Dynamic QR Ticket Generation: Generates a unique .png QR code containing ticket IDs and event details for every registration.

Registration Windows: Organizers can manually "Toggle" an event to Open or Closed.

Admin Oversight: Complete authority to delete users, events, and manage organizers.

Automated Clean-up: Deleting an event or user automatically removes associated registration records to keep the database clean.

Responsive UI: Built with Bootstrap for a clean look on both mobile and desktop.

🛠 Technical Details
Backend: Python / Flask

ORM: SQLAlchemy (SQLite)

Security: Flask-Session based authentication.

Exceptions: Custom logic to handle unique email constraints and seat availability.

Developed for Engineering Students - Flask/Python Web Projects.