""" creates test instance of app """
from unittest.mock import patch

import pytest
from bs4 import BeautifulSoup
from flask import Flask, url_for
from flask_login import LoginManager, login_user, current_user

from config import User, db, Meal
from meals.windows_and_overlays import unexpanded_meal_window

valid_user = User(email="valid@email.com", phone="07456832759", password="secure password", role="end_user")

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
    app.register_blueprint(accounts_bp, name="test")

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

        valid_user.mfa_enabled = True
        valid_user.uri = "not_null"

        # creating 2 test meals with no video
        meal_one = Meal()
        meal_one.name = "Example Meal"
        meal_one.description = "Very tasty meal"
        meal_one.image = "images/placeholder.jpg"
        meal_one.video = None
        meal_one.ingredients = ["Salt", "Pickle"]
        meal_one.type = "Dinner"
        meal_one.kJ = 55
        meal_one.kcal = 404
        meal_one.carbohydrates = 3
        meal_one.fat = 43
        meal_one.protein = 656

        meal_two = Meal()
        meal_two.name = "Other Example Meal"
        meal_two.description = "Incredibly tasty meal"
        meal_two.image = "images/placeholder.jpg"
        meal_two.video = None
        meal_two.ingredients = ["Salt", "Jam"]
        meal_two.type = "Breakfast"
        meal_two.kJ = 41
        meal_two.kcal = 563
        meal_two.carbohydrates = 9
        meal_two.fat = 434
        meal_two.protein = 500

        valid_user.meals = [meal_one, meal_two]

        db.session.add(valid_user)
        db.session.add(meal_one)
        db.session.add(meal_two)
        db.session.commit()

        yield db
        db.drop_all()
        db.create_all()

def test_account_page_render(app, client, init_database):
    """tests that html code is generated to represent all meals correctly on account page, ensuring it renders and has
    correct values"""

    with app.app_context():
        with app.test_request_context():
            # so i can get image url outside of program
            with patch('flask.helpers.url_for', return_value='/static/images/placeholder.jpg'):
                login_user(valid_user)


                window = unexpanded_meal_window()
                html, ret_val = window.acc_page_render_all()
                assert ret_val == 200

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
                assert h3.text == "calories: 404 | Dinner"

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
                assert h3.text == "calories: 563 | Breakfast"

                p = window_two.find("p")
                assert p.text.strip() == "Incredibly tasty meal"

                a = window_two.find("a", string="DELETE")
                assert a

def test_meal_page_render(app, client, init_database):
    """tests that html code is generated to represent all meals correctly on meal page, ensuring it renders and has
    correct values"""

    with app.app_context():
        with app.test_request_context():

            window = unexpanded_meal_window()
            html, ret_val = window.meal_page_render_all()
            assert ret_val == 200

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
            assert h3.text == "calories: 404 | Dinner"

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
            assert h3.text == "calories: 563 | Breakfast"

            p = window_two.find("p")
            assert p.text.strip() == "Incredibly tasty meal"