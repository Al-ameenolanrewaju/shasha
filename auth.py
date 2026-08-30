from functools import wraps

from flask import redirect, render_template, request, session, url_for

from config import OWNER_EMAIL
from storage import load_users


def current_user():
    email = session.get('user_email')
    return next((user for user in load_users() if user.email == email), None)


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not current_user():
            next_url = url_for('home') + '#book' if request.method == 'POST' else request.path
            return redirect(url_for('login', next=next_url))
        return view(*args, **kwargs)
    return wrapped_view


def owner_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user = current_user()
        if not user:
            return redirect(url_for('login', next=request.path))
        if user.email != OWNER_EMAIL:
            return render_template('forbidden.html'), 403
        return view(*args, **kwargs)
    return wrapped_view
