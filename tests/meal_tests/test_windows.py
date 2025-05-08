""" creates test instance of app """
from unittest.mock import patch

import pytest
from bs4 import BeautifulSoup
from flask import Flask, url_for
from flask_login import LoginManager, login_user, current_user
from wtforms.validators import email

from config import User, db, Meal, meal_preferences, meal_types
from meals.windows_and_overlays import unexpanded_meal_window



@pytest.fixture
def app():
    app = Flask(__name__, template_folder="../../../templates")
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "Test"
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["RECAPTCHA_PUBLIC_KEY"] = "test"  # enable CAPTCHA for test
    app.config["RECAPTCHA_PRIVATE_KEY"] = "test"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SERVER_NAME"] = "localhost"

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

"""Create a test client from the Flask app"""
@pytest.fixture
def client(app):
    with app.app_context():
        with app.test_client() as client:

            yield client

""" creates test database """
@pytest.fixture
def init_database(app):
    with app.app_context():
        db.create_all()

        # creating test users, uri not needed but must not be null
        valid_user = User(email="valid@email.com", phone="07456832759", password="secure password", role="end_user", preference=meal_preferences.EASY)
        valid_user.mfa_enabled = True
        valid_user.uri = "not_null"
        db.session.commit()

        # creating 2 test meals with no video
        meal_one = Meal(valid_user.id, name="Example Meal", description="Very tasty meal", ingredients="Salt, Pickle",
                        cook_steps="steps1", kcal=404, kJ=55, fat=43, carbohydrates=3, protein=656,
                        preference=meal_preferences.EASY, type=meal_types.LUNCH)

        meal_two = Meal(valid_user.id, name="Other Example Meal", description="Incredibly tasty meal", ingredients="Salt, Jam",
                        cook_steps="steps2", kcal=563, kJ=41, fat=434, carbohydrates=9, protein=500,
                        preference=meal_preferences.EASY, type=meal_types.LUNCH)

        meal_one.image = "/static/images/placeholder.jpg"
        meal_two.image = "/static/images/placeholder.jpg"

        valid_user.current_meals = [meal_one, meal_two]


        db.session.add(meal_one)
        db.session.add(meal_two)
        db.session.commit()

        yield db, valid_user
        db.drop_all()
        db.create_all()

def test_account_page_render(app, client, init_database):
    """tests that html code is generated to represent all meals correctly on account page, ensuring it renders and has
    correct values"""

    with app.app_context():
        with app.test_request_context():
            # so i can get image url outside of program
            with patch('flask.helpers.url_for', return_value='/static/images/placeholder.jpg'):
                valid_user = User.query.filter_by(email="valid@email.com").first()
                login_user(valid_user)


                window = unexpanded_meal_window()
                html = window.acc_page_render_all()
                print(html)

                # parse generated html
                soup = BeautifulSoup(html, "html.parser")

                # find all windows
                windows = soup.find_all("div", class_="window")

                assert len(windows) == 2

                window_one = windows[0]
                window_two = windows[1]

                # checking window 1 is rendered correctly
                h2 = window_one.find("h2")
                assert h2
                assert h2.a.text.strip() == "Example Meal"

                img = window_two.find("img")
                assert img["src"] == "/static/images/placeholder.jpg"
                assert img["alt"] == "meal image"

                h3 = window_one.find("h3")
                assert h3.text == "calories: 404.0 | Lunch | Easy "

                p = window_one.find("p")
                assert p.text.strip() == "Very tasty meal"

                a = window_one.find("a", string="DELETE")
                assert a


                # checking window 2 is rendered correctly
                h2 = window_two.find("h2")
                assert h2
                assert h2.a.text.strip() == "Other Example Meal"

                img = window_two.find("img")
                assert img["src"] == "/static/images/placeholder.jpg"
                assert img["alt"] == "meal image"

                h3 = window_two.find("h3")
                assert h3.text == "calories: 563.0 | Lunch | Easy "

                p = window_two.find("p")
                assert p.text.strip() == "Incredibly tasty meal"

                a = window_two.find("a", string="DELETE")
                assert a

def test_meal_page_render(app, client, init_database):
    """tests that html code is generated to represent all meals correctly on meal page, ensuring it renders and has
    correct values"""

    db, valid_user = init_database

    with app.app_context():
        with app.test_request_context():

            login_user(valid_user)

            window = unexpanded_meal_window()
            html = window.meal_page_render_all()

            # parse generated html
            soup = BeautifulSoup(html, "html.parser")

            # find all windows
            windows = soup.find_all("div", class_="window")

            assert len(windows) == 2

            window_one = windows[0]
            window_two = windows[1]

            # checking window 1 is rendered correctly
            h2 = window_one.find("h2")
            assert h2
            assert h2.a.text.strip() == "Example Meal"

            img = window_one.find("img")
            assert img["src"] == "/static/images/placeholder.jpg"
            assert img["alt"] == "meal image"

            h3 = window_one.find("h3")
            assert h3.text == "Calories: 404.0 | Lunch | Easy"

            p = window_one.find("p")
            assert p.text.strip() == "Very tasty meal"


            # checking window 2 is rendered correctly
            h2 = window_two.find("h2")
            assert h2
            assert h2.a.text.strip() == "Other Example Meal"

            img = window_two.find("img")
            assert img["src"] == "/static/images/placeholder.jpg"
            assert img["alt"] == "meal image"

            h3 = window_two.find("h3")
            assert h3.text == "Calories: 563.0 | Lunch | Easy"

            p = window_two.find("p")
            assert p.text.strip() == "Incredibly tasty meal"