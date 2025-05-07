import pytest
from bs4 import BeautifulSoup
from flask import Flask
from flask_login import LoginManager, login_user, current_user
from mypyc.irbuild.prepare import prepare_init_method
from wtforms.validators import email

from config import db, User, mail, meal_preferences


@pytest.fixture
def app():
    app = Flask(__name__, template_folder="../../../templates")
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


        db.session.add(valid_user)
        db.session.commit()

        yield db, valid_user
        db.drop_all()
        db.create_all()

def test_account_render(app, client, init_database):
    db, valid_user = init_database
    with app.app_context():
        with app.test_request_context():
            login_user(valid_user)

            response = client.get("/account", follow_redirects=True)

            response = response.data.decode("utf-8")

            soup = BeautifulSoup(response, "html.parser")

            info = soup.find('div', class_='account_info')

            assert info

            info = info.get_text()

            assert 'valid@email.com' in info
            assert "07456832759" in info
            assert "Easy" in info

def test_preference_change(app, client, init_database):
    db, valid_user = init_database
    with app.app_context():
        with app.test_request_context():
            login_user(valid_user)

            response = client.post("/account/change_preference", data={"preference": meal_preferences.HIGHPROTEIN.name, "submit": "Submit"}
                                   , follow_redirects=True)


            assert b"Preference updated" in response.data

            assert current_user.preference == meal_preferences.HIGHPROTEIN.name

