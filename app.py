from flask import Flask, render_template
from flask_migrate import Migrate
from flask_login import LoginManager
from models import db
from models.models import User
import os

# ------------------- App Configuration ------------------- #
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['SECRET_KEY'] = 'iit-mad1-project'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Recommended

# ------------------- Initialize DB and Migrate ------------------- #
db.init_app(app)
migrate = Migrate(app, db)

# ------------------- Initialize Login Manager ------------------- #
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'user.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ------------------- Main Dashboard Route ------------------- #
@app.route('/')
def main_dashboard():
    return render_template('main_dashboard.html')

# ------------------- Register Blueprints ------------------- #
from controllers.user_controller import user_bp
from controllers.admin_controller import admin_bp

app.register_blueprint(user_bp)
app.register_blueprint(admin_bp)

# ------------------- Create Tables ------------------- #
with app.app_context():
    db.create_all()

# ------------------- Run App ------------------- #
if __name__ == '__main__':
    app.run(debug=True)
