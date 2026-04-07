from flask import Flask, render_template, redirect, url_for, request, flash, session
from models import db, User, Event, Registration
from datetime import datetime
import random
import string
import qrcode
import os

app = Flask(__name__)
app.secret_key = 'mysecretkey123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///events.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ── Generate random ticket ID ─────────────────────────────────────────────────
def generate_ticket_id():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

# ── Create tables + default admin on first run ────────────────────────────────
with app.app_context():
    db.create_all()
    if not User.query.filter_by(role='admin').first():
        admin = User(
            name='Admin',
            email='admin@eventhub.com',
            password='admin@123',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("✅ Admin created: admin@eventhub.com / admin@123")

# ══════════════════════════════════════════════════════════════════════════════
# HOME
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/')
def index():
    events = Event.query.filter_by(is_open=True).all()
    return render_template('index.html', events=events)

# ══════════════════════════════════════════════════════════════════════════════
# STUDENT SIGNUP
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name     = request.form['name']
        email    = request.form['email']
        password = request.form['password']

        existing = User.query.filter_by(email=email).first()
        if existing:
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))

        new_user = User(name=name, email=email, password=password, role='attendee')
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

# ══════════════════════════════════════════════════════════════════════════════
# LOGIN
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email, password=password).first()

        if user:
            session['user_id']   = user.id
            session['user_name'] = user.name
            session['user_role'] = user.role
            flash(f'Welcome, {user.name}!', 'success')

            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'organizer':
                return redirect(url_for('organizer_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Wrong email or password.', 'danger')

    return render_template('login.html')

# ══════════════════════════════════════════════════════════════════════════════
# LOGOUT
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

# ══════════════════════════════════════════════════════════════════════════════
# STUDENT DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/student/dashboard')
def student_dashboard():
    if 'user_id' not in session or session['user_role'] != 'attendee':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))

    regs = Registration.query.filter_by(user_id=session['user_id']).all()
    return render_template('student_dashboard.html', registrations=regs)

# ══════════════════════════════════════════════════════════════════════════════
# ORGANIZER DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/organizer/dashboard')
def organizer_dashboard():
    if 'user_id' not in session or session['user_role'] != 'organizer':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))

    events = Event.query.filter_by(organizer_id=session['user_id']).all()
    org_registrations = Registration.query.filter_by(user_id=session['user_id']).all()
    return render_template('organizer_dashboard.html',
                           events=events,
                           org_registrations=org_registrations)

# ══════════════════════════════════════════════════════════════════════════════
# CREATE EVENT (organizer only)
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/organizer/create_event', methods=['GET', 'POST'])
def create_event():
    if 'user_id' not in session or session['user_role'] != 'organizer':
        flash('Only organizers can create events.', 'danger')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title       = request.form['title']
        description = request.form['description']
        category    = request.form['category']
        capacity    = int(request.form['capacity'])
        event_date  = datetime.strptime(request.form['event_date'], '%Y-%m-%dT%H:%M')

        new_event = Event(
            title=title, description=description,
            category=category, capacity=capacity,
            seats_left=capacity, event_date=event_date,
            organizer_id=session['user_id'], is_open=True
        )
        db.session.add(new_event)
        db.session.commit()
        flash('Event created successfully!', 'success')
        return redirect(url_for('organizer_dashboard'))

    return render_template('create_event.html')

# ══════════════════════════════════════════════════════════════════════════════
# TOGGLE OPEN / CLOSE EVENT
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/toggle_event/<int:event_id>')
def toggle_event(event_id):
    if session.get('user_role') not in ['organizer', 'admin']:
        return redirect(url_for('login'))

    event = Event.query.get_or_404(event_id)
    event.is_open = not event.is_open
    db.session.commit()
    flash('Event status updated.', 'info')

    if session['user_role'] == 'admin':
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('organizer_dashboard'))

# ══════════════════════════════════════════════════════════════════════════════
# VIEW REGISTRANTS (organizer)
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/organizer/registrants/<int:event_id>')
def view_registrants(event_id):
    if session.get('user_role') != 'organizer':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))

    event = Event.query.get_or_404(event_id)
    registrations = Registration.query.filter_by(event_id=event_id).all()
    return render_template('registrants.html', event=event, registrations=registrations)

# ══════════════════════════════════════════════════════════════════════════════
# ADMIN DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Admin access only.', 'danger')
        return redirect(url_for('login'))

    events     = Event.query.all()
    users      = User.query.all()
    organizers = User.query.filter_by(role='organizer').all()
    return render_template('admin_dashboard.html',
                           events=events,
                           users=users,
                           organizers=organizers)

# ══════════════════════════════════════════════════════════════════════════════
# ADMIN: CREATE ORGANIZER
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/admin/create_organizer', methods=['GET', 'POST'])
def create_organizer():
    if session.get('user_role') != 'admin':
        flash('Admin access only.', 'danger')
        return redirect(url_for('login'))

    if request.method == 'POST':
        name     = request.form['name']
        email    = request.form['email']
        password = request.form['password']

        existing = User.query.filter_by(email=email).first()
        if existing:
            flash('Email already exists.', 'danger')
            return redirect(url_for('create_organizer'))

        org = User(name=name, email=email, password=password, role='organizer')
        db.session.add(org)
        db.session.commit()
        flash(f'Organizer "{name}" created!', 'success')
        return redirect(url_for('admin_dashboard'))

    return render_template('create_organizer.html')

# ══════════════════════════════════════════════════════════════════════════════
# ADMIN: DELETE EVENT
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/admin/delete_event/<int:event_id>')
def delete_event(event_id):
    if session.get('user_role') != 'admin':
        flash('Admin access only.', 'danger')
        return redirect(url_for('login'))

    Registration.query.filter_by(event_id=event_id).delete()
    event = Event.query.get_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    flash('Event deleted.', 'success')
    return redirect(url_for('admin_dashboard'))

# ══════════════════════════════════════════════════════════════════════════════
# ADMIN: DELETE USER
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/admin/delete_user/<int:user_id>')
def delete_user(user_id):
    if session.get('user_role') != 'admin':
        flash('Admin access only.', 'danger')
        return redirect(url_for('login'))

    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash("Cannot delete admin account.", 'danger')
        return redirect(url_for('admin_dashboard'))

    Registration.query.filter_by(user_id=user_id).delete()
    db.session.delete(user)
    db.session.commit()
    flash('User deleted.', 'success')
    return redirect(url_for('admin_dashboard'))

# ══════════════════════════════════════════════════════════════════════════════
# EVENT DETAIL
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/event/<int:event_id>')
def event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    already_registered = False

    if 'user_id' in session:
        existing = Registration.query.filter_by(
            user_id=session['user_id'], event_id=event_id
        ).first()
        already_registered = existing is not None

    return render_template('event_detail.html', event=event,
                           already_registered=already_registered)

# ══════════════════════════════════════════════════════════════════════════════
# REGISTER FOR EVENT (student + organizer allowed)
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/register_event/<int:event_id>', methods=['POST'])
def register_event(event_id):
    if 'user_id' not in session:
        flash('Please login first.', 'warning')
        return redirect(url_for('login'))

    if session['user_role'] == 'admin':
        flash('Admins cannot register for events.', 'warning')
        return redirect(url_for('event_detail', event_id=event_id))

    event = Event.query.get_or_404(event_id)

    if not event.is_open:
        flash('Registration is closed.', 'danger')
        return redirect(url_for('event_detail', event_id=event_id))

    if event.seats_left <= 0:
        flash('No seats available!', 'danger')
        return redirect(url_for('event_detail', event_id=event_id))

    existing = Registration.query.filter_by(
        user_id=session['user_id'], event_id=event_id
    ).first()
    if existing:
        flash('Already registered!', 'info')
        return redirect(url_for('event_detail', event_id=event_id))

    # Generate ticket ID
    ticket_id = generate_ticket_id()

    # Generate QR code
    qr_data = (
        f"EventHub Ticket\n"
        f"Event: {event.title}\n"
        f"Ticket ID: {ticket_id}\n"
        f"Name: {session['user_name']}\n"
        f"Date: {event.event_date.strftime('%d %b %Y')}"
    )
    qr = qrcode.make(qr_data)
    qr_folder = os.path.join('static', 'qrcodes')
    os.makedirs(qr_folder, exist_ok=True)
    qr_filename = f"{ticket_id}.png"
    qr.save(os.path.join(qr_folder, qr_filename))

    reg = Registration(
        user_id=session['user_id'],
        event_id=event_id,
        ticket_id=ticket_id,
        qr_code=qr_filename
    )
    event.seats_left -= 1
    db.session.add(reg)
    db.session.commit()

    flash(f'Registered! Your Ticket ID: {ticket_id}', 'success')

    if session['user_role'] == 'organizer':
        return redirect(url_for('organizer_dashboard'))
    return redirect(url_for('student_dashboard'))

# ══════════════════════════════════════════════════════════════════════════════
# MY TICKETS
# ══════════════════════════════════════════════════════════════════════════════
@app.route('/my_tickets')
def my_tickets():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    regs = Registration.query.filter_by(user_id=session['user_id']).all()
    return render_template('my_tickets.html', registrations=regs)

if __name__ == '__main__':
    app.run(debug=True)