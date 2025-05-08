import pytest
from bs4 import BeautifulSoup
from flask import Flask
from flask_login import LoginManager, login_user, current_user

from config import db, Meal, meal_preferences, meal_types, User, mail
from meals.forms import AddLeftoverForm, AddIngredientForm
from meals.helpers import generate_shopping_list


@pytest.fixture
def app():
    app = Flask(__name__, template_folder="../../templates")
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "Test"
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["RECAPTCHA_PUBLIC_KEY"] = "test"  # enable CAPTCHA for test
    app.config["RECAPTCHA_PRIVATE_KEY"] = "test"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["MAIL_DEFAULT_SENDER"] = "test@example.com"
    app.config["MAIL_TESTING"] = True

    # registering blueprints
    from accounts.views import accounts_bp
    from meals.views import meals_bp

    app.register_blueprint(accounts_bp)
    app.register_blueprint(meals_bp)

    # Initializing LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)

    mail.init_app(app)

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

        # creating 3 test meals with no video
        meal_one = Meal(valid_user.id, "meal one", "tasty meal", "shallots, salad, cheese"
                        , "steps1", 2, 2, 2, 2, 2, meal_preferences.HIGHPROTEIN, meal_types.LUNCH)

        meal_two = Meal(valid_user.id, "meal two", "scrummy meal", "shallots, beans, grass"
                        , "steps2", 2, 2, 2, 2, 2, meal_preferences.HIGHPROTEIN, meal_types.LUNCH)

        meal_three = Meal(valid_user.id, "meal three", "nice meal", "mince, salad, cheese"
                        , "steps3", 2, 2, 2, 2, 2, meal_preferences.HIGHPROTEIN, meal_types.LUNCH)

        valid_user.current_meals = [meal_one, meal_two, meal_three]


        db.session.add(valid_user)
        db.session.add(meal_one)
        db.session.add(meal_two)
        db.session.add(meal_three)
        db.session.commit()

        yield db, valid_user
        db.drop_all()
        db.create_all()

def test_shopping_list_generation(app, init_database, client):
    """tests that a shopping list is successfully generated for user"""

    db, valid_user = init_database
    with app.app_context():
        with app.test_request_context():
            login_user(valid_user)

            shopping_list = generate_shopping_list()

            assert shopping_list is not None
            assert shopping_list == ["shallots", "salad", "cheese", "beans", "grass", "mince"]
            assert current_user.shopping_list is not None
            assert current_user.shopping_list == "shallots, salad, cheese, beans, grass, mince"

def test_leftover_list_render(app, init_database, client):
    """tests that the shopping list for the user is correctly rendered"""

    db, valid_user = init_database

    with app.app_context():
        with app.test_request_context():
            login_user(valid_user)
            response = client.post("/shopping_list", follow_redirects=True)

            # assert that response contains correct list
            assert response.status_code == 200
            assert b"shallots" in response.data
            assert b"salad" in response.data
            assert b"cheese" in response.data
            assert b"beans" in response.data
            assert b"grass" in response.data
            assert b"mince" in response.data

            soup = BeautifulSoup(response.data, "html.parser")

            ingredients = soup.find_all("div", class_="ingredient")

            expected_ingredients = ["shallots", "salad", "cheese", "beans", "grass", "mince"]

            assert len(ingredients) == 6

            for l, i in zip(ingredients, range(5)):
                text = l.find("span", class_="ingredient-name")
                assert text is not None
                assert text.text == expected_ingredients[i]

def test_remove_leftover(app, init_database, client):
    """tests that the ingredient is removed when the link is clicked"""

    db, valid_user = init_database

    with app.app_context():
        with app.test_request_context():
            login_user(valid_user)
            generate_shopping_list()

            response = client.get("/remove_ingredient/shallots", follow_redirects=True)

            assert response.status_code == 200

            soup = BeautifulSoup(response.data, "html.parser")

            assert "shallots" not in soup.get_text()

            assert "shallots" not in current_user.get_shopping_list()

def test_add_form(app):
    """tests that the add ingredient form validates"""
    with app.app_context():
        with app.test_request_context():
            form = AddIngredientForm(data={'item': 'tomato'})
            assert form.validate() == True

def test_add_leftover(app, init_database, client):
    """tests that an ingredient is successfully added when the add form is completed"""

    db, valid_user = init_database
    with app.app_context():
        with app.test_request_context():
            login_user(valid_user)
            generate_shopping_list()

            response = client.post('/add_ingredient', data={'item': 'carrots'}, follow_redirects=True)

            assert response.status_code == 200
            soup = BeautifulSoup(response.data, "html.parser")

            assert "carrots" in soup.get_text()

            assert "carrots" in current_user.get_shopping_list()

def test_send_email(app, init_database, client):

    db, valid_user = init_database
    with app.app_context():

        with app.test_request_context():
            login_user(valid_user)
            generate_shopping_list()

        with mail.record_messages() as outbox:


            response = client.post("/send_email_ingredients", follow_redirects=True)

            assert response.status_code == 200
            assert b"email sent" in response.data

            # check email was successfully sent
            assert len(outbox) == 1
            msg = outbox[0]

            assert msg.subject == "Your Shopping List"
            assert msg.recipients == ["valid@email.com"]
            assert "shallots" in msg.html
            assert "salad" in msg.html
            assert "cheese" in msg.html
            assert "beans" in msg.html
            assert "grass" in msg.html
            assert "mince" in msg.html

