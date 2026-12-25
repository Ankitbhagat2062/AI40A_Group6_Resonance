from functools import wraps
from flask import session, redirect, url_for, request, flash, abort, g
from app.models.user import UserModel


def load_current_user():
    """Load currently authenticated user into flask.g if session contains user_id."""
    user_id = session.get("user_id")
    if not user_id:
        g.current_user = None
        return None
    user = UserModel.find_by_id(user_id)
    if not user:
        session.pop("user_id", None)
        g.current_user = None
        return None
    g.current_user = user
    return user


def login_required(view_func):
    """Protect routes so unauthenticated visitors are redirected to login."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        user = getattr(g, "current_user", None) or load_current_user()
        if not user:
            flash("Please sign in to access calculators, the breed quiz, articles, and your profile.", "info")
            return redirect(url_for("auth.login", next=request.path))
        return view_func(*args, **kwargs)

    return wrapped


def admin_required(view_func):
    """Restrict access to administrator accounts; return custom 403 otherwise."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        user = getattr(g, "current_user", None) or load_current_user()
        if not user:
            return redirect(url_for("auth.login", next=request.path))
        if user.get("role") != "admin":
            abort(403)
        return view_func(*args, **kwargs)

    return wrapped
