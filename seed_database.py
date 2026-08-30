import json
from pathlib import Path

from main import app
from models import Service, db


with app.app_context():
    db.create_all()
    if Service.query.count() == 0:
        services = json.loads(Path('services.json').read_text(encoding='utf-8'))
        db.session.add_all(Service(**service) for service in services)
        db.session.commit()
        print(f'Seeded {len(services)} services into MySQL.')
    else:
        print('Services table already contains data; nothing was changed.')
