
import pytest
from flask import Flask
from flask_login import LoginManager, login_user, current_user

from config import User, db, Meal, meal_preferences, meal_types
from meals.forms import AddMealReviewForm
from bs4 import BeautifulSoup



@pytest.fixture
def app():
    app = Flask(__name__, template_folder="../../templates")
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "Test"
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["RECAPTCHA_PUBLIC_KEY"] = "test"  # enable CAPTCHA for test
    app.config["RECAPTCHA_PRIVATE_KEY"] = "test"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    from accounts.views import accounts_bp
    from meals.views import meals_bp

    app.register_blueprint(accounts_bp)
    app.register_blueprint(meals_bp)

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

        valid_user = User(email="valid@email.com", phone="07456832759", password="secure password", role="end_user", preference= meal_preferences.EASY)

        valid_user.mfa_enabled = True
        valid_user.uri = "not_null"

        meal_one = Meal(valid_user.id, "meal one", "tasty meal", "shallots, salad, cheese"
                        , "steps1", 2, 2, 2, 2, 2, meal_preferences.HIGHPROTEIN, meal_types.LUNCH)

        meal_two = Meal(valid_user.id, "meal two", "scrummy meal", "shallots, beans, grass"
                        , "steps2", 2, 2, 2, 2, 2, meal_preferences.HIGHPROTEIN, meal_types.LUNCH)

        meal_three = Meal(valid_user.id, "meal three", "nice meal", "mince, salad, cheese"
                        , "steps3", 2, 2, 2, 2, 2, meal_preferences.HIGHPROTEIN, meal_types.LUNCH)

        valid_user.past_meals = [meal_one, meal_two, meal_three]


        db.session.add(valid_user)
        db.session.add(meal_one)
        db.session.add(meal_two)
        db.session.add(meal_three)
        db.session.commit()

        yield db, valid_user
        db.drop_all()
        db.create_all()

def test_add_review_form(app):
    """tests that the add review form validates"""
    with app.app_context():
        with app.test_request_context():
            form = AddMealReviewForm(data={'meal': 'meal one', 'body': 'nice'})
            assert form.validate() == True
