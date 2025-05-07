import unittest
from config import db, Meal, User, meal_preferences, meal_types, app

class TestMealModel(unittest.TestCase):

    def setUp(self):
        self.app_context = app.app_context()
        self.app_context.push()
        db.drop_all()
        db.create_all()

        self.user = User(email='testuser2@gmail.com', phone='123456789', role='end_user',
                         preference=meal_preferences.HIGHPROTEIN, password='testpass1!')
        self.user.uri = 'https://example.com/testuser'
        db.session.add(self.user)
        db.session.commit()

        self.meal = Meal(userid=self.user.id, name='Protein Pancakes',
            description='High-protein breakfast pancakes',
            ingredients='Oats, Banana, Eggs, Protein Powder',
            cook_steps='Blend, cook in pan',
            kcal=350.0,
            kJ=1464.0,
            fat=10.0,
            carbohydrates=30.0,
            protein=25.0,
            preference=meal_preferences.HIGHPROTEIN,
            type=meal_types.BREAKFAST
        )

        db.session.add(self.meal)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_meal_creation(self):
        meal = Meal.query.filter_by(name='Protein Pancakes').first()
        self.assertIsNotNone(meal, "Meal should be found in the database")
        self.assertEqual(meal.kcal, 350.0)
        self.assertEqual(meal.type, meal_types.BREAKFAST)

    def test_enum_fields_are_set(self):
        self.assertIsInstance(self.meal.preference, meal_preferences)
        self.assertIsInstance(self.meal.type, meal_types)
