
import os
from flask import Flask, render_template

from flask import Flask, render_template, session, request, abort
from app.models.database import Database
import config
from app.routes.userroutes import UserRoutes   # NEW

def create_app():
    # STEP 1: Create the Flask application
    app = Flask(_name_)
    app.secret_key = config.SECRET_KEY

    # STEP 2: Initialize database tables
    with app.app_context():
        Database.create_tables()

    userroutes = UserRoutes()                      # NEW
    app.register_blueprint(userroutes.registerBlueprint())  # NEW

    return app