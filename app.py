from flask import Flask, render_template, redirect, url_for, flash, request
from models import db, User, Role, Title, Department
from flask_wtf import CSRFProtect
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here' # Change this to a random secret key!
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///faculty.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
csrf = CSRFProtect(app)

# Create tables using app context
with app.app_context():
    db.create_all()

# Import and register routes
from routes import *

if __name__ == '__main__':
    app.run(debug=True)