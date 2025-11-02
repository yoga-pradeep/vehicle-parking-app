from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.models import db, ParkingLot, ParkingSpot, ParkingHistory, User
from datetime import datetime


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == "POST":
        email = request.form['email']
        password = request.form['password']

        if email == 'admin@gmail.com' and password == 'admin@123':
            flash('Admin login successful!', 'success')
            return redirect(url_for('admin.admin_dashboard'))
        else:
            flash('Invalid admin credentials!', 'danger')
            return redirect(url_for('admin.admin_login'))
    else:
        return render_template('admin_login.html')

@admin_bp.route('/dashboard')
def admin_dashboard():
   
    all_lots = ParkingLot.query.all()
    return render_template('admin_dashboard.html', parking_lots=all_lots)


@admin_bp.route('/lot/<int:lot_id>/spots')
def view_spots(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    spots = ParkingSpot.query.filter_by(lot_id=lot_id).all()

    enriched_spots = []
    for spot in spots:
        latest_booking = ParkingHistory.query.filter_by(
            spot_id=spot.id
        ).order_by(ParkingHistory.booking_time.desc()).first()

        if latest_booking and latest_booking.released_at is None:
            user = User.query.get(latest_booking.user_id)
            enriched_spots.append({
                'spot_number': spot.spot_number,
                'status': 'Reserved',
                'username': user.username if user else '-',
                'vehicle_number': latest_booking.vehicle_number if latest_booking else '-',
                'timestamp': latest_booking.booking_time.strftime('%d-%m-%Y %H:%M:%S') if latest_booking else '-'
            })
        else:
            enriched_spots.append({
                'spot_number': spot.spot_number,
                'status': 'Available',
                'username': '-',
                'vehicle_number': '-',
                'timestamp': '-'
            })

    return render_template('view_spots.html', lot=lot, enriched_spots=enriched_spots)



@admin_bp.route('/lot/create', methods=['GET', 'POST'])
def create_lot():
    if request.method == 'POST':
        location_name = request.form['location_name']
        address = request.form['address']
        pin_code = request.form['pin_code']
        max_spots = int(request.form['max_spots'])
        price_per_hour = float(request.form['price_per_hour'])

        lot = ParkingLot(
            location_name=location_name,
            address=address,
            pin_code=pin_code,
            max_spots=max_spots,
            price_per_hour=price_per_hour
        )
        db.session.add(lot)
        db.session.commit()

        
        for i in range(1, max_spots + 1):
            spot = ParkingSpot(
                lot_id=lot.id,
                spot_number=str(i),
                status='A'
            )
            db.session.add(spot)
        db.session.commit()

        flash('Parking lot created with spots!', 'success')
        return redirect(url_for('admin.admin_dashboard'))
    return render_template('create_lot.html')

@admin_bp.route('/lot/<int:lot_id>/edit', methods=['GET', 'POST'])
def edit_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    if request.method == 'POST':
        lot.location_name = request.form['location_name']
        lot.address = request.form['address']
        lot.pin_code = request.form['pin_code']
        lot.price_per_hour = float(request.form['price_per_hour'])
        db.session.commit()
        flash('Parking lot updated!', 'success')
        return redirect(url_for('admin.admin_dashboard'))
    return render_template('edit_lot.html', lot=lot)

@admin_bp.route('/lot/<int:lot_id>/delete', methods=['POST'])
def delete_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    ParkingSpot.query.filter_by(lot_id=lot.id).delete()
    db.session.delete(lot)
    db.session.commit()
    flash('Parking lot and its spots deleted!', 'success')
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/users/bookings')
def view_user_bookings():
    bookings = (db.session.query(Booking, User, ParkingLot, ParkingSpot)
    .join(User, Booking.user_id == User.id)
    .join(ParkingLot, Booking.lot_id == ParkingLot.id )
    .join(ParkingSpot, Booking.spot_id == ParkingSpot.id)
    .all()
    )
    
    return render_template('admin_user_bookings.html', bookings=bookings)




