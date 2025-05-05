import pytest
from flask import Flask

from config import app, db, User, Meal
from meals.helpers import meals_by_preference


@pytest.fixture
def client():
    """setting up test client and test mail / SMS mode"""
    app = Flask(__name__, template_folder="../../../templates")
    app.config["TESTING"] = True
    with app.app_context():
        with app.test_client() as client:
            yield client

@pytest.fixture
def init_database():
    """initialises DB and creates test user"""

    db.create_all()

    # creating test users and meals, uri not needed but must not be null
    valid_user = User(email="example@email.com", phone="07456832759", role="end_user", password="secure password", preference="HIGHPROTEIN")
    valid_user.mfa_enabled = True
    valid_user.uri = "not_null"

    meal_one = Meal(userid=1, name="meal one", description="description1", ingredients="Salt", cook_steps="cooking1",
                    kcal=1, kJ=1, fat=1, carbohydrates=1, protein=1, type="BREAKFAST", preference="LOWCAL")

    meal_two = Meal(userid=1, name="meal two", description="description2", ingredients="Salt", cook_steps="cooking2",
                    kcal=1, kJ=1, fat=1, carbohydrates=1, protein=1, type="BREAKFAST", preference="HIGHPROTEIN")

    meal_three = Meal(userid=1, name="meal three", description="description3", ingredients="Salt", cook_steps="cooking3",
                    kcal=1, kJ=1, fat=1, carbohydrates=1, protein=1, type="BREAKFAST", preference="VEGETARIAN")

    meal_four = Meal(userid=1, name="meal four", description="description4", ingredients="Salt", cook_steps="cooking4",
                    kcal=1, kJ=1, fat=1, carbohydrates=1, protein=1, type="BREAKFAST", preference="HIGHPROTEIN")

    db.session.add(valid_user)
    db.session.add(meal_one)
    db.session.add(meal_two)
    db.session.add(meal_three)
    db.session.add(meal_four)
    db.session.commit()

    yield db
    db.session.remove()
    db.drop_all()
    db.create_all()

def test_preference_ordering(client, init_database):
    """tests that meals are correctly ordered by preference"""
    with client.app_context():
        ordered_meals = meals_by_preference("HIGHPROTEIN")

        assert len(ordered_meals) == 4
        assert ordered_meals[0].preference == "HIGHPROTEIN"
        assert ordered_meals[1].preference == "HIGHPROTEIN"
        assert ordered_meals[2].preference == "LOWCAL"
        assert ordered_meals[3].preference == "VEGETARIAN"