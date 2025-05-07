import unittest
from config import db, User, meal_preferences, app
from datetime import datetime

class TestUserModel(unittest.TestCase):

    def setUp(self):
        self.app_context = app.app_context()
        self.app_context.push()
        db.drop_all()
        db.create_all()

        self.user = User(email='testuser@gmail.com',
                         phone='123456789', role='end_user',
                         preference=meal_preferences.HIGHPROTEIN,
                         password='testpass1!')
        self.user.uri = 'https://example.com/testuser'
        self.user.last_choice = datetime.now()
        db.session.add(self.user)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_user_creation(self):
        user = User.query.filter_by(email='testuser@gmail.com').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.preference, meal_preferences.HIGHPROTEIN)

    def test_password_verification(self):
        self.assertTrue(self.user.verify_password('testpass1!'))
        self.assertFalse(self.user.verify_password('wrongpass'))

    def test_get_id(self):
        self.assertIsInstance(self.user.get_id(), str)

    def test_get_end_time(self):
        seconds = self.user.get_end_time()
        self.assertIsInstance(seconds, int)
        self.assertGreaterEqual(seconds, 0)

