import os
from flask import Flask
from models import db

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['SECRET_KEY'] = 'iit-mad1-project''
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    if 'users' not in inspector.get_table_names():
        if os.path.exists('parking.db'):
            os.remove('parking.db')
        db.create_all()
        print("Database and tables created.")
    else:
        print("Database and tables already exist.")
