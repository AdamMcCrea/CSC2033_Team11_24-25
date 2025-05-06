

import pytest
from flask import Flask
from flask_login import LoginManager, login_user, current_user

from config import User, db, Meal
from meals.forms import AddLeftoverForm
from meals.helpers import generate_leftover_list
from meals.views import leftover_list
from bs4 import BeautifulSoup

@pytest.fixture()
def app():
    app = Flask(__name__, template_folder="../../templates")
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "Test"
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["RECAPTCHA_PUBLIC_KEY"] = "test"  # enable CAPTCHA for test
    app.config["RECAPTCHA_PRIVATE_KEY"] = "test"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    # registering blueprints
    from accounts.views import accounts_bp
    from meals.views import meals_bp

    app.register_blueprint(accounts_bp)
    app.register_blueprint(meals_bp)

    # Initializing LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        db.init_app(app)
        yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def init_database(app):
    with app.app_context():
        db.create_all()

        # creating test users, uri not needed but must not be null
        valid_user = User(email="valid@email.com", phone="07456832759", password="secure password", role="end_user")

        valid_user.mfa_enabled = True
        valid_user.uri = "not_null"

        meal_one = Meal(valid_user.id, "meal_one", "Delicious meal", "Onion, potato, chicken"
                        , "steps1", 2, 2, 2, 2, 2)
        meal_two = Meal(valid_user.id, "meal_two", "Sublime meal", "Mince, pasta, tomato"
                        , "steps2", 2, 2, 2, 2, 2)
        meal_three = Meal(valid_user.id, "meal_three", "Easy meal", "chicken, oil, salt"
                        , "steps3", 2, 2, 2, 2, 2)

        valid_user.past_meals = [meal_one, meal_two, meal_three]

        db.session.add(valid_user)
        db.session.add(meal_one)
        db.session.add(meal_two)
        db.session.add(meal_three)
        db.session.commit()

        yield db, valid_user
        db.drop_all()
        db.create_all()

def test_previous_meals(app, init_database, client):
    """test that the previous meals are shown to the user"""
    db, valid_user = init_database
    with app.app_context():
        with app.test_request_context():
            login_user(valid_user)

            previous_meals = current_user.past_meals

            assert previous_meals is not None
            assert previous_meals == ["meal_one", "meal_two", "meal_three"]
            assert current_user.past_meals is not None
            assert current_user.past_meals == "meal_one, meal_two, meal_three"