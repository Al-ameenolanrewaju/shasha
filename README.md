# Shasha Hair setup

The app uses MySQL through SQLAlchemy. Create the database once in MySQL:

```sql
CREATE DATABASE shasha_hair CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Set the connection in `.env`:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost/shasha_hair
```

Then create the tables:

```powershell
python init_db.py
```

Or create the tables and import the starter services in one step:

```powershell
python seed_database.py
```

Finally start the app:

```powershell
python main.py
```

The database models live in `models.py`. `User`, `Service`, and `Booking` are MySQL tables managed by SQLAlchemy.