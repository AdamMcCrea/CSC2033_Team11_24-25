import time

import pytest
from bs4 import BeautifulSoup
from flask import Flask
from flask_login import LoginManager, login_user, current_user


from config import db, meal_preferences, meal_types, Meal, User


@pytest.fixture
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

    db.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))


    with app.app_context():

        yield app

"""Create a test client from the Flask app"""
@pytest.fixture
def client(app):
    return app.test_client()

""" creates test database """
@pytest.fixture
def init_database(app):
    with app.app_context():
        db.create_all()

        # creating test users, uri not needed but must not be null
        valid_user = User(email="valid@email.com", phone="07456832759", password="secure password", role="end_user", preference= meal_preferences.EASY)

        valid_user.mfa_enabled = True
        valid_user.uri = "not_null"

        # creating 3 test meals with no video
        meal_one = Meal(None, "meal one", "tasty meal", "shallots, salad, cheese"
                        , "images/placeholder.jpg", 2, 2, 2, 2, 2, meal_preferences.HIGHPROTEIN, meal_types.LUNCH)
        meal_one.image = "images/placeholder.jpg"

        meal_two = Meal(None, "meal two", "scrummy meal", "shallots, beans, grass"
                        , "images/placeholder.jpg", 8, 2, 2, 2, 2, meal_preferences.FAST, meal_types.BREAKFAST)
        meal_two.image = "images/placeholder.jpg"

        meal_three = Meal(None, "meal three", "nice meal", "mince, salad, cheese"
                        , "images/placeholder.jpg", 70, 2, 2, 2, 2, meal_preferences.EASY, meal_types.DINNER)
        meal_three.image = "images/placeholder.jpg"



        db.session.add(valid_user)
        db.session.add(meal_one)
        db.session.add(meal_two)
        db.session.add(meal_three)
        db.session.commit()

        yield db, valid_user, meal_one, meal_two, meal_three
        db.drop_all()
        db.create_all()

def test_meal_render_default(app, client, init_database):
    db, valid_user, meal_one, meal_two, meal_three = init_database
    with app.app_context():
        with app.test_request_context():
            login_user(valid_user)

            response = client.get("/meal_selection", follow_redirects=True)

            assert response.status_code == 200

            response = response.data.decode("utf-8")

            print(response)

            soup = BeautifulSoup(response, "html.parser")

            meals = soup.find_all('div', class_="window")

            assert meals

            assert len(meals) == 3

            assert 'meal three' in meals[0].get_text()
            assert "nice meal" in meals[0].get_text()
            assert "Calories: 70.0 | Dinner | Easy" in meals[0].get_text()

            assert 'meal one' in meals[1].get_text()
            assert "tasty meal" in meals[1].get_text()
            assert "Calories: 2.0 | Lunch | High Protein" in meals[1].get_text()

            assert 'meal two' in meals[2].get_text()
            assert "scrummy meal" in meals[2].get_text()
            assert "Calories: 8.0 | Breakfast | Fast" in meals[2].get_text()

def test_add_meal(app, client, init_database):
    db, valid_user, meal_one, meal_two, meal_three = init_database
    with app.app_context():
        with app.test_request_context():
            valid_user = db.session.merge(valid_user)
            meal_one = db.session.merge(meal_one)
            login_user(valid_user)

            response = client.post("/add_meal/1", follow_redirects=True)

            assert response.status_code == 200

            assert b"Meal Added" in response.data

            assert meal_one in current_user.current_meals

            # makes sure duplicate meal is not added
            response = client.post("/add_meal/1", follow_redirects=True)

            assert response.status_code == 200
            assert b"You have already added this meal" in response.data

def test_remove_meal(app, client, init_database):
    db, valid_user, meal_one, meal_two, meal_three = init_database
    with app.app_context():
        with app.test_request_context():
            valid_user = db.session.merge(valid_user)
            meal_one = db.session.merge(meal_one)
            login_user(valid_user)

            valid_user.current_meals.append(meal_one)

            response = client.post("/remove_meal/1", follow_redirects=True)

            assert response.status_code == 200

            assert b"Meal Removed" in response.data

            assert meal_one not in current_user.current_meals

def test_search_meal(app, client, init_database):
    db, valid_user, meal_one, meal_two, meal_three = init_database
    with app.app_context():
        with app.test_request_context():
            valid_user = db.session.merge(valid_user)
            login_user(valid_user)

            response = client.post("/search_meals", data={"search": "three"}, follow_redirects=True)

            assert response.status_code == 200

            assert b"meal three" in response.data

            assert b"meal one" not in response.data

            assert b"meal two" not in response.data









