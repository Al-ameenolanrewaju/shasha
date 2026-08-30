from datetime import date, timedelta

from flask import redirect, render_template, request, url_for

from auth import owner_required
from models import Service, Category, Stylist, GalleryImage, Review
from storage import (delete_service, get_booking_count, get_service_count,
                     get_user_count, load_bookings, load_services, load_users,
                     save_services, load_categories, save_categories, delete_category,
                     load_stylists, save_stylists, delete_stylist,
                     load_gallery_images, save_gallery_images, delete_gallery_image,
                     load_reviews, get_review_by_id)


def register_routes(app):
    @app.route('/admin', methods=['GET', 'POST'], strict_slashes=False)
    @owner_required
    def admin():
        services = load_services()
        all_users = load_users()
        all_bookings = load_bookings()
        categories = load_categories()
        
        filter_type = request.args.get('filter', 'all')
        today_str = date.today().isoformat()
        tomorrow_str = (date.today() + timedelta(days=1)).isoformat()
        
        if filter_type == 'today':
            filtered_bookings = [b for b in all_bookings if b.date == today_str]
        elif filter_type == 'tomorrow':
            filtered_bookings = [b for b in all_bookings if b.date == tomorrow_str]
        else:
            filtered_bookings = all_bookings
        
        metrics = {
            'users': get_user_count(),
            'bookings': get_booking_count(),
            'services': get_service_count(),
        }
        import json
        
        bookings_for_calendar = []
        for b in all_bookings:
            # Need to format time '10:00 AM' -> '10:00:00'
            import datetime
            try:
                dt = datetime.datetime.strptime(f"{b.date} {b.time}", "%Y-%m-%d %I:%M %p")
                start_iso = dt.isoformat()
            except Exception:
                start_iso = b.date
            
            bookings_for_calendar.append({
                'title': f"{b.service} - {b.name}",
                'start': start_iso,
                'url': f"?filter=all",  # dummy url
                'color': '#17221d'
            })
            
        message = None
        error = None
        if request.method == 'POST':
            service_data = {
                'name': request.form.get('name', '').strip(),
                'description': request.form.get('description', '').strip(),
                'duration': request.form.get('duration', '').strip(),
                'price': request.form.get('price', '').strip(),
                'image_url': request.form.get('image_url', '').strip(),
            }
            category_id = request.form.get('category_id')
            if category_id:
                service_data['category_id'] = int(category_id)
                
            if not service_data['name'] or not service_data['description'] or not service_data['duration'] or not service_data['price']:
                error = 'Please complete the required service fields (name, description, duration, price).'
            else:
                service = Service(**service_data)
                services.append(service)
                save_services(services)
                message = f"{service.name} has been added to your service menu."
        elif request.args.get('deleted') == '1':
            message = "Service has been successfully deleted."
        return render_template('admin.html', services=services, message=message, error=error, metrics=metrics, users=all_users, bookings=filtered_bookings, current_filter=filter_type, categories=categories, bookings_json=json.dumps(bookings_for_calendar))

    @app.route('/admin/service/<int:service_id>/delete', methods=['POST'])
    @owner_required
    def admin_delete_service(service_id):
        delete_service(service_id)
        return redirect(url_for('admin', deleted=1))

    @app.route('/admin/categories', methods=['GET', 'POST'])
    @owner_required
    def admin_categories():
        categories = load_categories()
        error = None
        message = None
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            description = request.form.get('description', '').strip()
            if not name:
                error = 'Category name is required.'
            else:
                category = Category(name=name, description=description)
                categories.append(category)
                save_categories(categories)
                message = f"Category '{name}' added successfully."
        elif request.args.get('deleted') == '1':
            message = "Category deleted successfully."
            
        return render_template('admin_categories.html', categories=categories, error=error, message=message)

    @app.route('/admin/categories/<int:category_id>/delete', methods=['POST'])
    @owner_required
    def admin_delete_category(category_id):
        delete_category(category_id)
        return redirect(url_for('admin_categories', deleted=1))

    @app.route('/admin/stylists', methods=['GET', 'POST'])
    @owner_required
    def admin_stylists():
        stylists = load_stylists()
        error = None
        message = None
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            bio = request.form.get('bio', '').strip()
            working_hours = request.form.get('working_hours', '').strip()
            if not name:
                error = 'Stylist name is required.'
            else:
                stylist = Stylist(name=name, bio=bio, working_hours=working_hours)
                stylists.append(stylist)
                save_stylists(stylists)
                message = f"Stylist '{name}' added successfully."
        elif request.args.get('deleted') == '1':
            message = "Stylist deleted successfully."
            
        return render_template('admin_stylists.html', stylists=stylists, error=error, message=message)

    @app.route('/admin/stylists/<int:stylist_id>/delete', methods=['POST'])
    @owner_required
    def admin_delete_stylist(stylist_id):
        delete_stylist(stylist_id)
        return redirect(url_for('admin_stylists', deleted=1))

    @app.route('/admin/gallery', methods=['GET', 'POST'])
    @owner_required
    def admin_gallery():
        images = load_gallery_images()
        categories = load_categories()
        error = None
        message = None
        if request.method == 'POST':
            url = request.form.get('url', '').strip()
            caption = request.form.get('caption', '').strip()
            category_id = request.form.get('category_id')
            is_featured = request.form.get('is_featured') == 'on'
            
            if not url:
                error = 'Image URL is required.'
            else:
                image = GalleryImage(url=url, caption=caption, is_featured=is_featured)
                if category_id:
                    image.category_id = int(category_id)
                images.append(image)
                save_gallery_images(images)
                message = "Image added to gallery."
        elif request.args.get('deleted') == '1':
            message = "Image removed from gallery."
            
        return render_template('admin_gallery.html', images=images, categories=categories, error=error, message=message)

    @app.route('/admin/reviews')
    @owner_required
    def admin_reviews():
        reviews = load_reviews()
        return render_template('admin_reviews.html', reviews=reviews, message=request.args.get('message'))

    @app.route('/admin/reviews/<int:review_id>/approve', methods=['POST'])
    @owner_required
    def admin_approve_review(review_id):
        review = get_review_by_id(review_id)
        if review:
            review.is_approved = not review.is_approved
            from storage import db
            db.session.commit()
        return redirect(url_for('admin_reviews', message="Review status updated."))

    @app.route('/admin/reviews/<int:review_id>/delete', methods=['POST'])
    @owner_required
    def admin_delete_review(review_id):
        review = get_review_by_id(review_id)
        if review:
            from storage import db
            db.session.delete(review)
            db.session.commit()
        return redirect(url_for('admin_reviews', message="Review deleted."))
