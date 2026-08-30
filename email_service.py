import resend
from flask import render_template

from config import OWNER_EMAIL, RESEND_API_KEY, RESEND_FROM_EMAIL


def send_booking_emails(booking):
    if not RESEND_API_KEY or RESEND_API_KEY.startswith('re_placeholder'):
        return

    resend.api_key = RESEND_API_KEY
    customer_email = render_template('emails/booking_confirmation.html', booking=booking)
    owner_email = render_template('emails/booking_owner.html', booking=booking)
    resend.Emails.send({
        'from': RESEND_FROM_EMAIL,
        'to': [booking.email],
        'subject': 'Your Shasha Hair booking request',
        'html': customer_email,
    })
    if OWNER_EMAIL != booking.email:
        resend.Emails.send({
            'from': RESEND_FROM_EMAIL,
            'to': [OWNER_EMAIL],
            'reply_to': booking.email,
            'subject': f"New booking request from {booking.name}",
            'html': owner_email,
        })
