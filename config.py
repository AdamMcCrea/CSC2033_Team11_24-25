from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import MetaData
from flask_bcrypt import Bcrypt
from flask_admin.contrib.sqla import ModelView
from flask_mail import Mail, Message
import pyotp
import secrets
import os

app = Flask(__name__)

#Secret key for MFA setup
app.config['SECRET_KEY'] = secrets.token_hex(16)

# Database setup
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///csc2033.db'
app.config['SQLALCHEMY_ECHO'] = True
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Flask mail setup
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'mealplanner.eatwellproject@gmail.com'
app.config['MAIL_PASSWORD'] = 'nsrj haim vneb onqs'
app.config['MAIL_DEFAULT_SENDER'] = 'mealplanner.eatwellproject@gmail.com'
app.config['MAIL_MAX_EMAILS'] = None

# Twilio SMS setup


# setting up mail instance for emails
mail = Mail(app)

# Defines naming convention
metadata = MetaData(
    naming_convention={
    "ix": 'ix_%(column_0_label)s',
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
    }
)

db = SQLAlchemy(app, metadata=metadata)
migrate = Migrate(app, db)

bcrypt = Bcrypt()

# Database tables
class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)

    # User authentication info
    email = db.Column(db.String(100), nullable=False, unique=True)
    password_hash = db.Column(db.String(128), nullable=False)

    phone = db.Column(db.String(100), nullable=False)

    # MFA
    mfa_key = db.Column(db.String(32), nullable=False, default=pyotp.random_base32)
    mfa_enabled = db.Column(db.Boolean, nullable=False, default=False)

    role = db.Column(db.String(50), nullable=False, default='end_user')
    uri = db.Column(db.String(255), nullable=False)

    def __init__(self, email, phone, role):
        self.email = email
        self.phone = phone
        self.role = role

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    # Method to verify password
    def verify_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    def get_id(self):
        return str(self.id)

class UserView(ModelView):
    column_display_pk = True
    column_hide_backrefs = False
    column_list = ('id', 'email', 'password', 'phone', 'role', 'mfa_key', 'mfa_enabled', 'uri')

# Twilio configuration for SMS
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', 'your-account-sid')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', 'your-auth-token')
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', 'your-phone-number')
