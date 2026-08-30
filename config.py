import os
from pathlib import Path

from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
SERVICES_FILE = BASE_DIR / 'services.json'
USERS_FILE = BASE_DIR / 'users.json'
BOOKINGS_FILE = BASE_DIR / 'bookings.json'
OWNER_EMAIL = os.environ.get('SHASHA_OWNER_EMAIL', 'owner@shashahair.com').lower()
RESEND_API_KEY = os.environ.get('RESEND_API_KEY', '')
RESEND_FROM_EMAIL = os.environ.get('RESEND_FROM_EMAIL', 'Shasha Hair <bookings@shashahair.com>')
raw_db_url = os.environ.get('DATABASE_URL', 'mysql+pymysql://root:password@localhost/shasha_hair')
if raw_db_url.startswith('postgres://'):
    raw_db_url = raw_db_url.replace('postgres://', 'postgresql://', 1)
DATABASE_URL = raw_db_url
PAYSTACK_SECRET_KEY = os.environ.get('PAYSTACK_SECRET_KEY', 'sk_test_placeholder_key')

oauth = OAuth()

def configure_oauth(app):
    oauth.init_app(app)
    return oauth.register(
        name='google',
        client_id=os.environ.get('GOOGLE_CLIENT_ID'),
        client_secret=os.environ.get('GOOGLE_CLIENT_SECRET'),
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={'scope': 'openid email profile'},
    )
