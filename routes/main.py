from flask import render_template, request, session, jsonify, redirect, url_for


from auth import current_user, login_required
from config import OWNER_EMAIL
from models import Booking
from storage import load_bookings, load_services, save_bookings, load_stylists, get_booking_by_id


def register_routes(app):
    @app.route('/')
    def home():
        from storage import load_gallery_images
        return render_template('home.html', services=load_services(), stylists=load_stylists(), gallery_images=load_gallery_images(), user=current_user(), owner_email=OWNER_EMAIL)

    @app.route('/sitemap.xml')
    def sitemap():
        from flask import make_response
        base_url = request.host_url[:-1]
        pages = [
            {'loc': f"{base_url}/", 'changefreq': 'weekly', 'priority': '1.0'},
            {'loc': f"{base_url}/login", 'changefreq': 'monthly', 'priority': '0.8'}
        ]
        sitemap_xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        for page in pages:
            sitemap_xml += f"  <url>\n    <loc>{page['loc']}</loc>\n    <changefreq>{page['changefreq']}</changefreq>\n    <priority>{page['priority']}</priority>\n  </url>\n"
        sitemap_xml += '</urlset>'
        response = make_response(sitemap_xml)
        response.headers["Content-Type"] = "application/xml"
        return response

    @app.route('/robots.txt')
    def robots():
        from flask import make_response
        base_url = request.host_url[:-1]
        robots_txt = f"User-agent: *\nAllow: /\nDisallow: /admin\nDisallow: /account\n\nSitemap: {base_url}/sitemap.xml\n"
        response = make_response(robots_txt)
        response.headers["Content-Type"] = "text/plain"
        return response

    @app.route('/book', methods=['POST'])
    @login_required
    def book():
        stylist_id_str = request.form.get('stylist_id', '').strip()
        booking_data = {
            'name': request.form.get('name', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'service': request.form.get('service', '').strip(),
            'date': request.form.get('date', '').strip(),
            'time': request.form.get('time', '').strip(),
            'email': session['user_email'],
            'stylist_id': int(stylist_id_str) if stylist_id_str else None
        }
        if not all(v is not None and v != '' for k, v in booking_data.items() if k != 'stylist_id'):
            return render_template('home.html', services=load_services(), stylists=load_stylists(), user=current_user(), owner_email=OWNER_EMAIL, error='Please complete all required booking details.'), 400

        bookings = load_bookings()
        
        # Check if the time slot is already booked for this specific stylist
        if any(b.date == booking_data['date'] and b.time == booking_data['time'] and b.stylist_id == booking_data['stylist_id'] for b in bookings):
            return render_template('home.html', services=load_services(), stylists=load_stylists(), user=current_user(), owner_email=OWNER_EMAIL, error=f"The time slot {booking_data['time']} on {booking_data['date']} is already booked for this stylist."), 400

        booking = Booking(**booking_data)
        bookings.append(booking)
        save_bookings(bookings)
        
        # Try sending email
        try:
            from email_service import send_booking_emails
            send_booking_emails(booking)
        except Exception:
            app.logger.exception('Booking saved but confirmation email could not be sent.')

        return render_template('home.html', services=load_services(), stylists=load_stylists(), user=current_user(), owner_email=OWNER_EMAIL, booking=booking)



    @app.route('/booking/<int:booking_id>/cancel', methods=['POST'])
    @login_required
    def cancel_booking(booking_id):
        booking = get_booking_by_id(booking_id)
        if not booking:
            return redirect(url_for('account'))
            
        # Ensure user can only cancel their own bookings (or admin)
        user = current_user()
        if booking.email != user.email and user.email != OWNER_EMAIL:
            return redirect(url_for('account'))
            
        booking.status = 'cancelled'
        from storage import db
        db.session.commit()
        
        # Optionally send cancellation email
        try:
            from email_service import send_booking_emails
            # A future improvement could be a specific cancellation email template
        except Exception:
            pass
            
        return redirect(url_for('account'))

    @app.route('/booking/<int:booking_id>/review', methods=['POST'])
    @login_required
    def submit_review(booking_id):
        booking = get_booking_by_id(booking_id)
        if not booking:
            return redirect(url_for('account'))
            
        user = current_user()
        if booking.email != user.email:
            return redirect(url_for('account'))
            
        if booking.review:
            # Already reviewed
            return redirect(url_for('account'))
            
        rating = request.form.get('rating')
        comment = request.form.get('comment', '').strip()
        
        if rating:
            from models import Review
            from storage import save_review
            review = Review(booking_id=booking.id, rating=int(rating), comment=comment)
            save_review(review)
            
        return redirect(url_for('account'))

    @app.route('/api/booked-times')
    def booked_times():
        date = request.args.get('date')
        stylist_id = request.args.get('stylist_id')
        if not date:
            return jsonify([])
        bookings = load_bookings()
        booked = [b.time for b in bookings if b.date == date and (not stylist_id or str(b.stylist_id) == str(stylist_id))]
        return jsonify(booked)