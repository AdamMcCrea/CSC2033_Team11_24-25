import enum
import os
from datetime import timedelta, datetime
from functools import wraps

import click
import pyotp
from dotenv import load_dotenv
from flask import Flask, session, url_for, request, render_template
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from flask_admin.menu import MenuLink
from flask_admin.theme import Bootstrap4Theme
from flask_bcrypt import Bcrypt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import UserMixin, LoginManager, current_user
from flask_mail import Mail
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData
from werkzeug.exceptions import Forbidden, HTTPException

from security.security_logger import log_unauthorized_access

load_dotenv("config.env")

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SERVER_NAME"] = os.getenv("SERVER_NAME")
# enables CAPTCHA
app.config["RECAPTCHA_PUBLIC_KEY"] = os.getenv("RECAPTCHA_PUBLIC_KEY")
app.config["RECAPTCHA_PRIVATE_KEY"] = os.getenv("RECAPTCHA_PRIVATE_KEY")


# Database setup
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///csc2033.db"
app.config["SQLALCHEMY_ECHO"] = True
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


# attaching login manager
login_manager = LoginManager()
login_manager.init_app(app)


# Sets up user loader to load users into memory
@login_manager.user_loader
def load_user(user_id: int):  # type: ignore

    return User.query.get(int(user_id))


# Error message handling
@app.errorhandler(404)
def not_found_error(error: HTTPException) -> tuple:

    return render_template("errors/404.html"), 404


@app.errorhandler(400)
def bad_request_error(error: HTTPException) -> tuple:

    return render_template("errors/400.html"), 400


@app.errorhandler(401)
def unauthorised_error(error: HTTPException) -> tuple:

    return render_template("errors/401.html"), 401


@app.errorhandler(403)
def forbidden_error(error: HTTPException) -> tuple:

    return render_template("errors/403.html"), 403


@app.errorhandler(405)
def method_not_allowed_error(error: HTTPException) -> tuple:

    return render_template("errors/405.html"), 405


@app.errorhandler(408)
def timeout_error(error: HTTPException) -> tuple:

    return render_template("errors/408.html"), 408


@app.errorhandler(429)
def too_meany_requests_error(error: HTTPException) -> tuple:

    return render_template("errors/429.html"), 429


@app.errorhandler(500)
def internal_server_error(error: HTTPException) -> tuple:

    return render_template("errors/500.html"), 500


# Flask mail setup
app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER")
app.config["MAIL_PORT"] = os.getenv("MAIL_PORT")
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USE_SSL"] = False
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_DEFAULT_SENDER")
app.config["MAIL_MAX_EMAILS"] = None


# setting up mail instance for emails
mail = Mail(app)


# Defines naming convention
metadata = MetaData(
    naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }
)

db = SQLAlchemy(app, metadata=metadata)
migrate = Migrate(app, db)

bcrypt = Bcrypt()


# ENUMS for DB:
class meal_preferences(enum.Enum):
    """represents user preferences for meals, selected upon registration"""

    LOWCOST = "Low Cost"
    VEGETARIAN = "Vegetarian"
    EASY = "Easy"
    FAST = "Fast"
    LOWCAL = "Low Cal"
    HIGHPROTEIN = "High Protein"


class meal_types(enum.Enum):
    """represents the type of meal"""

    BREAKFAST = "Breakfast"
    LUNCH = "Lunch"
    DINNER = "Dinner"


# Association table for current meals and past meals to accommodate many-to-many relationships
current_meals_association = db.Table(
    "current_meals_association",
    db.metadata,
    db.Column("user_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("meal_id", db.Integer, db.ForeignKey("meals.id"), primary_key=True),
)

past_meals_association = db.Table(
    "past_meals_association",
    db.metadata,
    db.Column("user_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("meal_id", db.Integer, db.ForeignKey("meals.id"), primary_key=True),
)

all_reviews_association = db.Table(
    "all_reviews_association",
    db.metadata,
    db.Column("meal_id", db.Integer, db.ForeignKey("meals.id"), primary_key=True),
    db.Column("review_id", db.Integer, db.ForeignKey("reviews.id"), primary_key=True),
)


class Meal(db.Model, UserMixin):  # type: ignore
    """meal class to represent a meal stored in the db with all required fields"""

    __tablename__ = "meals"

    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey("users.id"))
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(100), nullable=False, unique=True)
    ingredients = db.Column(db.String(100), nullable=False)
    cook_steps = db.Column(db.String(100), nullable=False)
    image = db.Column(db.String(255), nullable=True)
    video = db.Column(db.String(255), nullable=True)

    kcal = db.Column(db.Float, nullable=False)
    kJ = db.Column(db.Float, nullable=False)
    fat = db.Column(db.Float, nullable=False)
    carbohydrates = db.Column(db.Float, nullable=False)
    protein = db.Column(db.Float, nullable=False)

    preference = db.Column(db.Enum(meal_preferences), nullable=False)
    type = db.Column(db.Enum(meal_types), nullable=False)

    all_reviews = db.relationship("Review", secondary=all_reviews_association)

    def __init__(
        self,
        userid: int | None,
        name: str,
        description: str,
        ingredients: str,
        cook_steps: str,
        kcal: float,
        kJ: float,
        fat: float,
        carbohydrates: float,
        protein: float,
        preference: meal_preferences,
        type: meal_types,
    ):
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
        self.preference = preference
        self.type = type


# Database tables
class User(db.Model, UserMixin):  # type: ignore
    """user class to represent a user in the db"""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    # User authentication info
    email = db.Column(db.String(100), nullable=False, unique=True)
    password_hash = db.Column(db.String(128), nullable=False)

    phone = db.Column(db.String(100), nullable=False)

    # MFA
    mfa_key = db.Column(db.String(32), nullable=False)
    mfa_enabled = db.Column(db.Boolean, nullable=False, default=False)

    role = db.Column(db.String(50), nullable=False)
    uri = db.Column(db.String(255), nullable=False)

    last_choice = db.Column(db.DateTime(), nullable=True)

    preference = db.Column(db.Enum(meal_preferences), nullable=False)

    leftover_list = db.Column(db.String(1000), nullable=True)
    shopping_list = db.Column(db.String(1000), nullable=True)

    # accommodating many-to-many relationship via association tables
    past_meals = db.relationship(
        "Meal", secondary=past_meals_association, backref="past_users"
    )

    current_meals = db.relationship(
        "Meal", secondary=current_meals_association, backref="current_users"
    )

    def __init__(
        self,
        email: str,
        phone: str,
        role: str,
        preference: meal_preferences,
        password: str,
    ):
        self.email = email
        self.phone = phone
        self.role = role
        self.preference = preference
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")
        self.mfa_key = pyotp.random_base32()

    def set_password(self, password: str) -> None:
        """hashes a given password, setting it as the user's password"""
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    # Method to verify password
    def verify_password(self, password: str) -> bool:
        """verifies a given password against the hashed password that is stored"""
        return bcrypt.check_password_hash(self.password_hash, password)

    def verify_mfa(self, pin: str) -> bool:
        """verifies the given pin against the pin generated by a user's mfa key, and the otp sent to a user's email"""
        verified = False

        if (
            pyotp.TOTP(self.mfa_key).verify(pin)
            or session.get("otp") == pin
            or self.role == "sec_admin"
            or self.role == "db_admin"
        ):
            verified = True
        return verified

    def get_id(self) -> str:
        return str(self.id)

    def get_leftover_list(self) -> str:
        return self.leftover_list

    def get_shopping_list(self) -> str:
        return self.shopping_list

    def get_end_time(self) -> int:
        """returns the time when users must make new meal choices in seconds"""
        stored_date = self.last_choice
        end_time = stored_date + timedelta(weeks=1)

        delta = end_time - datetime.now()
        remaining_secs = max(0, int(delta.total_seconds()))
        return remaining_secs


class Review(db.Model, UserMixin):  # type: ignore
    """represents a review which a user can leave for a meal"""

    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    target_meal = db.Column(db.String(100), nullable=False)
    body = db.Column(db.String(1000), nullable=True)

    def __init__(self, target_meal: str, body: str):
        self.target_meal = target_meal
        self.body = body


def role_required(*roles):  # type: ignore
    """throws a forbidden exception if a user accesses a view function they do not have access to based on their role"""

    def decorator(func):  # type: ignore
        @wraps(func)
        def wrapper(*args, **kwargs):  # type: ignore
            if not current_user.is_authenticated or current_user.role not in roles:
                log_unauthorized_access(current_user, request.url, request.remote_addr)  # type: ignore
                raise Forbidden("You do not have permission to access this page")
            return func(*args, **kwargs)

        return wrapper

    return decorator


class MainIndexLink(MenuLink):
    def get_url(self) -> str:
        return url_for("index")


class MealView(ModelView):
    column_display_pk = True
    column_hide_backrefs = False
    column_list = (
        "id",
        "userid",
        "name",
        "description",
        "ingredients",
        "cook_steps",
        "image",
        "pdf",
        "video",
        "kcal",
        "kJ",
        "fat",
        "carbohydrates",
        "protein",
    )

    # making security pages only available to security admins
    def is_accessible(self) -> bool | Exception:
        if not current_user.is_authenticated or current_user.role != "db_admin":
            raise Forbidden("You do not have permission to access the database tables.")
        return True


class UserView(ModelView):
    column_display_pk = True
    column_hide_backrefs = False
    column_list = (
        "id",
        "email",
        "password_hash",
        "phone",
        "role",
        "mfa_key",
        "mfa_enabled",
        "uri",
        "current_meals",
        "past_meals",
        "leftover_list",
        "preference",
    )

    # making db admin pages only accessible to db admins
    def is_accessible(self) -> bool | Exception:
        if not current_user.is_authenticated or current_user.role != "db_admin":
            raise Forbidden("You do not have permission to access the database tables.")
        return True


admin = Admin(app, name="DB Admin", theme=Bootstrap4Theme(fluid=True))
admin._menu = admin._menu[1:]
admin.add_link(MainIndexLink(name="Home Page"))
admin.add_view(UserView(User, db.session))
admin.add_view(MealView(Meal, db.session))

# Setting rate limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["500 per minute"])
limiter.init_app(app)

# IMPORT BLUEPRINTS
from accounts.views import accounts_bp  # noqa

from meals.views import meals_bp  # noqa

from security.views import security_bp  # noqa


# REGISTER BLUEPRINTS
app.register_blueprint(accounts_bp)  # type: ignore

app.register_blueprint(meals_bp)  # type: ignore

app.register_blueprint(security_bp)  # type: ignore


@app.cli.command(name="seed")
def seed() -> None:
    """seeds meals and admin accounts in the db when run"""
    db.drop_all()
    db.create_all()

    # add admin users
    sec_admin = User(
        email="sec_admin@email.com",
        phone="1234567890",
        role="sec_admin",
        preference=meal_preferences.EASY,
        password="Password#123",
    )
    sec_admin.uri = "not null"

    db_admin = User(
        email="db_admin@email.com",
        phone="1234567890",
        role="db_admin",
        preference=meal_preferences.EASY,
        password="Password#123",
    )
    db_admin.uri = "not null"

    # add meals
    breakfast_burrito = Meal(
        None,
        "Breakfast Burritos",
        "Fluffy eggs, cheese, and your choice of bacon or sausage wrapped in a warm tortilla.",
        "tortilla bread, eggs, milk, tomatoes, spring onions, bell pepper, cheese",
        "instructions/breakfast_burrito_instructions.PNG",
        507,
        2055,
        15,
        82,
        45.5,
        meal_preferences.HIGHPROTEIN,
        meal_types.BREAKFAST,
    )
    breakfast_burrito.image = "meal_images/breakfast_burrtios.jpg"

    carbonara = Meal(
        None,
        "Pasta Carbonara",
        (
            "A classic Roman pasta made with eggs, Pecorino Romano, crispy pancetta, and black pepper — creamy, "
            "rich, and satisfying."
        ),
        "dried pasta, bacon, spring onions, soft cheese, egg, milk, hard cheese, parsley",
        "instructions/carbonara_instructions.PNG",
        409,
        1711,
        9,
        61,
        26.9,
        meal_preferences.FAST,
        meal_types.DINNER,
    )
    carbonara.image = "meal_images/pasta_carbonara.jpg"
    carbonara.video = "videos/carbonara_video2.mp4"

    chilli_con_carne = Meal(
        None,
        "Chilli Con-Carne",
        "A hearty stew of spiced ground beef, beans, tomatoes, and chili peppers — bold, smoky, and full of flavor.",
        "beef mince, onion, garlic, tomatoes, tomato puree, bell pepper, mushrooms, beef stock, dried rice",
        "instructions/chilli_con_carne_instrusctions.PNG",
        700,
        2355,
        39,
        87,
        59.4,
        meal_preferences.HIGHPROTEIN,
        meal_types.DINNER,
    )
    chilli_con_carne.image = "meal_images/chilli_con_carne.jpg"

    jacket_potato = Meal(
        None,
        "Jacket Potato",
        "Crispy on the outside, fluffy on the inside — a baked potato.",
        "potatoes, olive oil, chicken breasts, oregano, tomatoes, spring onions, yogurt, pesto",
        "instructions/jacket_potato_instructions.PNG",
        579,
        1365,
        23,
        54,
        21.2,
        meal_preferences.EASY,
        meal_types.LUNCH,
    )

    jacket_potato.image = "meal_images/jacket_potato.png"

    kedgree = Meal(
        None,
        "Kedgree",
        "A fragrant mix of flaked smoked fish, spiced rice, and boiled eggs — a comforting Anglo-Indian classic.",
        "dried rice, eggs, fish, curry powder, peas, parsley",
        "instructions/kedgree_instructions.PNG",
        659,
        1587,
        45.5,
        52.2,
        32.5,
        meal_preferences.FAST,
        meal_types.DINNER,
    )
    kedgree.image = "meal_images/kedgree.jpg"

    meatball_sauce = Meal(
        None,
        "Pasta and Meatballs",
        "Tender meatballs served over a bed of pasta, topped with rich tomato sauce and a sprinkle of Parmesan.",
        "onion, garlic, beef mince, tomatoes, tomato puree, mushrooms, bell pepper",
        "instructions/meatball_sauce_instructions.PNG",
        896,
        2467,
        43.2,
        74,
        32.5,
        meal_preferences.LOWCOST,
        meal_types.DINNER,
    )

    meatball_sauce.image = "meal_images/meatball_sauce.jpg"

    potato_tray = Meal(
        None,
        "Potato Tray Bake",
        "Roasted potatoes, seasoned with herbs and olive oil, baked to golden perfection — a simple, flavorful dish.",
        "potatoes, onion, bell pepper, pine nuts, pesto",
        "instructions/potato_tray_instructions.PNG",
        896,
        2467,
        43.2,
        74,
        32.5,
        meal_preferences.VEGETARIAN,
        meal_types.LUNCH,
    )
    potato_tray.image = "meal_images/potato_tray.jpg"

    salmon_pasta = Meal(
        None,
        "Salmon Pasta",
        "Delicate chunks of salmon tossed with pasta in a creamy, zesty sauce — a rich and satisfying dish.",
        "salmon, dried pasta, spring onions, broccoli, peas, cheese, lemon, parsley",
        "instructions/salmon_pasta_instructions.PNG",
        642,
        1232,
        64.2,
        32,
        45.3,
        meal_preferences.HIGHPROTEIN,
        meal_types.DINNER,
    )
    salmon_pasta.image = "meal_images/salmon_pasta.png"

    db.session.add_all(
        [
            db_admin,
            sec_admin,
            breakfast_burrito,
            chilli_con_carne,
            jacket_potato,
            kedgree,
            meatball_sauce,
            carbonara,
            potato_tray,
            salmon_pasta,
        ]
    )

    db.session.commit()
    click.echo(">>>Database seeded successfully")
