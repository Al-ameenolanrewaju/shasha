from flask import redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from auth import current_user, login_required
from config import OWNER_EMAIL
from models import User
from storage import load_bookings, load_users, save_users


def register_routes(app, google):
	@app.route('/register', methods=['GET', 'POST'])
	def register():
		if current_user():
			return redirect(url_for('account'))
		error = None
		if request.method == 'POST':
			name = request.form.get('name', '').strip()
			email = request.form.get('email', '').strip().lower()
			password = request.form.get('password', '')
			users = load_users()
			if not name or not email or len(password) < 8:
				error = 'Enter your name and email, and use a password with at least 8 characters.'
			elif any(user.email == email for user in users):
				error = 'An account with that email already exists.'
			else:
				users.append(User(name=name, email=email, password=generate_password_hash(password)))
				save_users(users)
				session['user_email'] = email
				return redirect(url_for('account'))
		return render_template('auth.html', mode='register', error=error)

	@app.route('/login', methods=['GET', 'POST'])
	def login():
		if current_user():
			return redirect(request.args.get('next') or url_for('account'))
		error = None
		if request.method == 'POST':
			email = request.form.get('email', '').strip().lower()
			password = request.form.get('password', '')
			user = next((item for item in load_users() if item.email == email), None)
			if not user or not user.password or not check_password_hash(user.password, password):
				error = 'That email and password combination was not recognised.'
			else:
				session['user_email'] = email
				return redirect(request.form.get('next') or url_for('account'))
		return render_template('auth.html', mode='login', error=error, next=request.args.get('next', ''))

	@app.route('/login/google')
	def google_login():
		if not google.client_id or not google.client_secret:
			return render_template('auth.html', mode='login', error='Google sign-in is not configured yet.', next=request.args.get('next', '')), 503
		session['login_next'] = request.args.get('next', '')
		return google.authorize_redirect(url_for('google_callback', _external=True))

	@app.route('/login/google/callback')
	def google_callback():
		try:
			token = google.authorize_access_token()
			profile = token.get('userinfo') or google.userinfo()
		except Exception:
			return render_template('auth.html', mode='login', error='Google sign-in could not be completed.', next=''), 400
		email = profile.get('email', '').strip().lower()
		if not email or profile.get('email_verified') is False:
			return render_template('auth.html', mode='login', error='Google did not provide a verified email address.', next=''), 400
		users = load_users()
		if not any(user.email == email for user in users):
			users.append(User(name=profile.get('name') or email.split('@')[0], email=email, auth_provider='google'))
			save_users(users)
		session['user_email'] = email
		return redirect(session.pop('login_next', '') or url_for('account'))

	@app.route('/logout')
	def logout():
		session.clear()
		return redirect(url_for('home'))

	@app.route('/account', methods=['GET', 'POST'])
	@login_required
	def account():
		user = current_user()
		error = None
		message = None
		
		if request.method == 'POST':
			name = request.form.get('name', '').strip()
			phone = request.form.get('phone', '').strip()
			
			if not name:
				error = 'Name cannot be empty.'
			else:
				user.name = name
				user.phone = phone
				from storage import db
				db.session.commit()
				message = 'Profile updated successfully.'
				
		bookings = [booking for booking in load_bookings() if booking.email == user.email]
		return render_template('account.html', user=user, bookings=bookings, owner_email=OWNER_EMAIL, error=error, message=message)
