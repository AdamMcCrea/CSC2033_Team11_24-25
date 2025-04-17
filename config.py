import pyotp
from flask import Flask
from flask_admin.contrib.sqla import ModelView
from flask_bcrypt import Bcrypt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import UserMixin, LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData

app = Flask(__name__)

app.config['SECRET_KEY'] = "Very secret key that needs to be hardcoded later in development"

# enables CAPTCHA
#app.config["RECAPTCHA_PUBLIC_KEY"] = "add new key"
#app.config["RECAPTCHA_PRIVATE_KEY"] = "add new key"

# Database setup
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///csc2033.db'
app.config['SQLALCHEMY_ECHO'] = True
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# attaching login manager
login_manager = LoginManager()
login_manager.init_app(app)


# Sets up user loader to load users into memory
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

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


class Meal(db.Model, UserMixin):
    __tablename__ = 'meals'

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'))
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(100), nullable=False, unique=True)
    ingredients = db.Column(db.String(100), nullable=False)
    cook_steps = db.Column(db.String(100), nullable=False, unique=True)
    image = db.Column(db.String(255), nullable=True)  # Path or URL to the image
    pdf = db.Column(db.String(255), nullable=True)  # Path or URL to the PDF
    video = db.Column(db.String(255), nullable=True)

    kcal = db.Column(db.Float, nullable=False)
    kJ = db.Column(db.Float, nullable=False)
    fat = db.Column(db.Float, nullable=False)
    carbohydrates = db.Column(db.Float, nullable=False)
    protein = db.Column(db.Float, nullable=False)
    user = db.relationship('User', back_populates='meals')

    def __init__(self, userid, name, description, ingredients, cook_steps, kcal, kJ, fat,
                 carbohydrates, protein):
        self.userid = userid
        self.name = name
        self.description = description
        self.ingredients = ingredients
        self.cook_steps = cook_steps
        self.kcal = kcal
        self.kJ = kJ
        self.fat = fat
        self.carbohydrates = carbohydrates
        self.protein = protein




# Database tables
class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)

    # User authentication info
    email = db.Column(db.String(100), nullable=False, unique=True)
    password_hash = db.Column(db.String(128), nullable=False)

    phone = db.Column(db.String(100), nullable=False)

    # MFA
    mfa_key = db.Column(db.String(32), nullable=False, default=pyotp.random_base32)
    mfa_enabled = db.Column(db.Boolean, nullable=False, default=False)

    role = db.Column(db.String(50), nullable=False)
    uri = db.Column(db.String(255), nullable=False)

    def __init__(self, email, phone, password):
        self.email = email
        self.phone = phone
        self.role = "end_user"
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    # Method to verify password
    def verify_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    def verify_mfa(self, pin):
        return pyotp.TOTP(self.mfa_key).verify(pin)

    def get_id(self):
        return str(self.id)


class MealView(ModelView):
    column_display_pk = True
    column_hide_backrefs = False
    column_list = ('id', 'userid', 'name', 'description', 'ingredients', 'cooking_steps', 'kcal','kJ','fat','carbs',
                   'protein')


class UserView(ModelView):
    column_display_pk = True
    column_hide_backrefs = False
    column_list = ('id', 'email', 'password', 'phone', 'role', 'mfa_key', 'mfa_enabled', 'uri')

# Setting rate limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["500 per minute"])
limiter.init_app(app)

# IMPORT BLUEPRINTS
from accounts.views import accounts_bp
from meals.views import meals_bp


# REGISTER BLUEPRINTS
app.register_blueprint(accounts_bp)
app.register_blueprint(meals_bp)
