from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db
from flask_login import login_required, current_user, login_user
from models.models import User, ParkingLot, ParkingSpot, Booking, ParkingHistory
from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash

user_bp = Blueprint('user', __name__, url_prefix='/user')


@user_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == "POST":
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        mobile_no = request.form['mobile_no']

        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash('Username or email already exists!', 'danger')
            return redirect(url_for('user.register'))

        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, mobile_no=mobile_no, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful!', 'success')
        return redirect(url_for('user.login'))
    return render_template('register.html')



from flask_login import login_user

@user_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)  # ✅ THIS IS CRUCIAL
            flash('Login successful!', 'success')
            return redirect(url_for('user.user_dashboard', user_email=user.email))
        else:
            flash('Invalid Email or password!', 'danger')
            return redirect(url_for('user.login'))
    return render_template('login.html')



@user_bp.route('/dashboard/<user_email>', methods=['GET', 'POST'])
@login_required
def user_dashboard(user_email):
    user = User.query.filter_by(email=user_email).first()
    if not user:
        return "User not found", 404

    user_id = user.id
   
    parking_lots = []
    for lot in ParkingLot.query.all():
        available_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
        if available_spots > 0:
            lot.available_spots = available_spots
            parking_lots.append(lot)

    history = ParkingHistory.query.filter_by(user_id=user_id, released_at=None).order_by(ParkingHistory.booking_time.desc()).all()
    message = ""


    if request.method == 'POST' and 'book_action' in request.form:
        lot_id = request.form.get('lot_id')
        vehicle_number = request.form.get('vehicle_number')
        lot = ParkingLot.query.get(lot_id)

        if lot:
            
            available_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
            if available_spots > 0:
                spot = None
                
                spot = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').first()

                if spot:
                    spot.status = 'R'
                    spot.occupied_by = user_id
                    db.session.add(spot)

                    new_booking = Booking(
                        user_email=user_email,
                        lot_id=lot.id,
                        spot_id=spot.id,
                        vehicle_number=vehicle_number,
                        reservation_time=datetime.now()
                    )
                    db.session.add(new_booking)

                    new_history = ParkingHistory(
                        user_id=user_id,
                        lot_id=lot.id,
                        spot_id=spot.id,
                        vehicle_number=vehicle_number,
                        booking_time=datetime.now()
                    )
                    db.session.add(new_history)

                    db.session.commit()
                    
                    return redirect(url_for('user.user_dashboard', user_email=user.email))
                else:
                    message = "No available spots in this lot."
            else:
                message = "No available spots in this lot."
        else:
            message = "Invalid parking lot or no spots available."

    reserved_spot = ParkingSpot.query.filter_by(occupied_by=user_id, status='R').first()

    return render_template(
        'user_dashboard.html',
        user=user,
        parking_lots=parking_lots,
        history=history,
        message=message,
        reserved_spot=reserved_spot,
        current_user=current_user
    )



@user_bp.route('/release/<int:spot_id>', methods=['GET', 'POST'])
@login_required
def release_spot(spot_id):
    user = current_user
    spot = ParkingSpot.query.get(spot_id)

    if request.method == 'POST':
        entry_time_str = request.form['entry_time']
        try:
            entry_time = datetime.strptime(entry_time_str, "%Y-%m-%dT%H:%M")
            release_time = datetime.now()
            duration = release_time - entry_time
            hours = round(duration.total_seconds() / 3600)
            price_per_hour = 20
            amount = hours * price_per_hour
        except Exception as e:
            flash(f"Error parsing time: {str(e)}", 'error')
            return redirect(url_for('release_spot', spot_id=spot_id))

        if spot and spot.occupied_by == user.id:
            spot.status = 'A'
            spot.occupied_by = None

            # Try to get vehicle_number from the latest booking/history for this user and spot
            latest_history = ParkingHistory.query.filter_by(user_id=user.id, spot_id=spot.id).order_by(ParkingHistory.booking_time.desc()).first()
            vehicle_number = latest_history.vehicle_number if latest_history else 'UNKNOWN'

            history = ParkingHistory(
                user_id=user.id,
                lot_id=spot.lot_id,
                spot_id=spot.id,
                timestamp=entry_time,
                release_time=release_time,
                amount=amount,
                vehicle_number=vehicle_number
            )
            db.session.add(history)
            db.session.commit()

            flash("Spot released successfully!", "success")
            return redirect(url_for('user.user_dashboard', user_email=user.email))

        flash("Spot release failed. Not authorized or spot already free.", "error")
        return redirect(url_for('user.user_dashboard', user_email=user.email))

    return render_template(
        "release_spot.html",
        spot=spot,
        user=user,
        lot_name=spot.lot.location_name if spot and spot.lot else None,
        spot_number=spot.spot_number if spot else None,
        vehicle_number=None,
        booked_time=None,
        release_time=None,
        entry_time=None,
        price=None,
        duration_hours=None,
        rate_per_hour=None
    )







@user_bp.route('/release/confirm/<int:history_id>', methods=['GET', 'POST'])
@login_required
def release_confirmation(history_id):
    history_entry = ParkingHistory.query.get(history_id)

    if not history_entry or history_entry.user_id != current_user.id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('user.user_dashboard', user_email=current_user.email))

    spot = ParkingSpot.query.get(history_entry.spot_id)
    lot = ParkingLot.query.get(history_entry.lot_id)

    if request.method == 'POST':
        action = request.form.get('action')
        entry_str = request.form.get('entry_time')  
        try:
            
            today_str = date.today().strftime('%Y-%m-%d')
            entry_time = datetime.strptime(f"{today_str} {entry_str}", "%Y-%m-%d %H:%M:%S")

            release_time = datetime.now()
            duration = release_time - entry_time
            total_hours = duration.total_seconds() / 3600

            rate = lot.price_per_hour
            total_price = round(total_hours * rate, 2)

            if action == 'calculate':
              
                return render_template(
                    'release_spot.html',
                    lot_name=lot.location_name,
                    spot_number=spot.spot_number,
                    vehicle_number=history_entry.vehicle_number,
                    booked_time=history_entry.booking_time,
                    release_time=release_time,
                    entry_time=entry_str,
                    price=total_price,
                    duration_hours=round(total_hours, 2),
                    rate_per_hour=rate
                )
            elif action == 'release':
                # Actually release the spot
                spot.status = 'A'
                spot.occupied_by = None
                db.session.add(spot)

                
                history_entry.released_at = release_time
                history_entry.amount_paid = total_price
                db.session.add(history_entry)
                db.session.commit()

                return redirect(url_for('user.user_dashboard', user_email=current_user.email))

        except Exception as e:
            print("Error:", e)
            flash("Error: Please enter time in HH:MM:SS format.", "danger")
            return redirect(request.url)

    return render_template(
        'release_spot.html',
        lot_name=lot.location_name,
        spot_number=spot.spot_number,
        vehicle_number=history_entry.vehicle_number,
        booked_time=history_entry.booking_time,
        release_time=datetime.now(),
        price=None
    )

