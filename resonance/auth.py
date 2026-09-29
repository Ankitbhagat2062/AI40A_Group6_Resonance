"""Clerk session verification. No local password or token logic."""

from functools import wraps

from clerk_backend_api import Clerk

try:
    from clerk_backend_api import AuthenticateRequestOptions, authenticate_request
except ImportError:  # SDK layout shifted across versions
    from clerk_backend_api.security.types import AuthenticateRequestOptions
    from clerk_backend_api.security import authenticate_request
from flask import abort, current_app, g, redirect, request, url_for

from resonance.models import User


def _auth_state():
    secret = current_app.config.get("CLERK_SECRET_KEY")
    if not secret or "replace_me" in secret:
        return None
    return authenticate_request(
        request,
        AuthenticateRequestOptions(
            secret_key=secret,
            jwt_key=current_app.config.get("CLERK_JWT_KEY"),
            authorized_parties=current_app.config.get("CLERK_AUTHORIZED_PARTIES") or None,
            accepts_token=["session_token"],
        ),
    )


def _profile_from_clerk(clerk_user_id: str) -> tuple[str, str]:
    client = Clerk(bearer_auth=current_app.config["CLERK_SECRET_KEY"])
    record = client.users.get(user_id=clerk_user_id)
    email = ""
    addresses = getattr(record, "email_addresses", None) or []
    if addresses:
        email = getattr(addresses[0], "email_address", "") or ""
    first = getattr(record, "first_name", None) or ""
    last = getattr(record, "last_name", None) or ""
    display = f"{first} {last}".strip() or email or "Guardian"
    return email, display


def hydrate_user() -> User | None:
    if getattr(g, "user", None) is not None:
        return g.user
    try:
        state = _auth_state()
    except Exception:
        g.user = None
        return None
    if state is None or not state.is_signed_in:
        g.user = None
        return None
    clerk_user_id = state.payload["sub"]
    existing = User.get_by_clerk_id(clerk_user_id)
    if existing:
        g.user = existing
        return existing
    try:
        email, display = _profile_from_clerk(clerk_user_id)
    except Exception:
        email, display = "", "Guardian"
    g.user = User.upsert_from_clerk(clerk_user_id, email, display)
    return g.user


def clerk_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = hydrate_user()
        if user is None:
            if request.accept_mimetypes.best == "application/json":
                abort(401)
            return redirect(url_for("main.sign_in"))
        return view(*args, **kwargs)

    return wrapper
