import os

from flask import Flask

from flask_migrate import Migrate

from config import DATABASE_URL, configure_oauth
from models import db
from routes import admin, auth, main as public_routes


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get('SHASHA_SECRET_KEY', 'change-this-shasha-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    migrate = Migrate(app, db)
    google = configure_oauth(app)
    public_routes.register_routes(app)
    auth.register_routes(app, google)
    admin.register_routes(app)
    return app


app = create_app()




if __name__ == '__main__':
    app.run(debug=True)

