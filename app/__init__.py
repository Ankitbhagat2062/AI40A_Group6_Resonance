# import os
# from flask import Flask, render_template, session, request, abort


# def create_app():
#     # STEP 1: Create the Flask application
#     app = Flask(__name__)

#     @app.route('/')
#     def home():
#         return render_template('home.html')
   
#     @app.route('/privacy')
#     def privacy():
#         return render_template('privacy.html')

#     @app.route('/terms')
#     def terms():
#         return render_template('terms.html')

#     @app.route('/contact')
#     def contact():
#         return render_template('contact.html')

#     @app.route('/about')
#     def about():
#         return render_template('about.html')

#     @app.errorhandler(403)
#     def forbidden(e):
#         return render_template("errors/403.html"), 403

#     @app.errorhandler(404)
#     def page_not_found(e):
#         return render_template("errors/404.html"), 404

#     @app.errorhandler(500)
#     def internal_error(e):
#         return render_template("errors/500.html"), 500

#     return app
import os
<<<<<<< HEAD
from flask import Flask, render_template

=======
from flask import Flask, render_template, session, request, abort
from app.models.database import Database
import config
from app.routes.userroutes import UserRoutes   # NEW
>>>>>>> d3497f7b234b6fad00053749901d1bc3a8b8adcc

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