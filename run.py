"""Development entrypoint. Uses Flask's built-in server (Werkzeug) — development only."""

from resonance import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
