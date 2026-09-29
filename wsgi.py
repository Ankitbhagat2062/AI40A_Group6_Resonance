"""Production WSGI entrypoint. Serve with Waitress (Windows) or Gunicorn (Linux)."""

from resonance import create_app

app = create_app()
