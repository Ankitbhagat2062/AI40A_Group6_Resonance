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
