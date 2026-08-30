import json

from models import Booking, Service, User, Stylist, Category, Payment, GalleryImage, Review, db


def load_services():
    return Service.query.order_by(Service.id).all()


def save_services(services):
    db.session.add_all(services)
    db.session.commit()


def delete_service(service_id):
    service = Service.query.get(service_id)
    if service:
        db.session.delete(service)
        db.session.commit()


def load_users():
    return User.query.order_by(User.id).all()


def save_users(users):
    db.session.add_all(users)
    db.session.commit()


def load_bookings():
    return Booking.query.order_by(Booking.id).all()


def save_bookings(bookings):
    db.session.add_all(bookings)
    db.session.commit()


def get_user_count():
    return User.query.count()



def get_booking_count():
    return Booking.query.count()


def get_service_count():
    return Service.query.count()


def load_categories():
    return Category.query.order_by(Category.id).all()

def save_categories(categories):
    db.session.add_all(categories)
    db.session.commit()

def delete_category(category_id):
    category = Category.query.get(category_id)
    if category:
        db.session.delete(category)
        db.session.commit()


def load_stylists():
    return Stylist.query.order_by(Stylist.id).all()

def save_stylists(stylists):
    db.session.add_all(stylists)
    db.session.commit()

def delete_stylist(stylist_id):
    stylist = Stylist.query.get(stylist_id)
    if stylist:
        db.session.delete(stylist)
        db.session.commit()

def save_payment(payment):
    db.session.add(payment)
    db.session.commit()

def get_payment_by_reference(reference):
    return Payment.query.filter_by(reference=reference).first()

def get_booking_by_id(booking_id):
    return Booking.query.get(booking_id)

def load_gallery_images():
    return GalleryImage.query.order_by(GalleryImage.id.desc()).all()

def save_gallery_images(images):
    db.session.add_all(images)
    db.session.commit()

def delete_gallery_image(image_id):
    image = GalleryImage.query.get(image_id)
    if image:
        db.session.delete(image)
        db.session.commit()

def load_reviews(approved_only=False):
    query = Review.query
    if approved_only:
        query = query.filter_by(is_approved=True)
    return query.order_by(Review.id.desc()).all()

def save_review(review):
    db.session.add(review)
    db.session.commit()

def get_review_by_id(review_id):
    return Review.query.get(review_id)
