from flask import Blueprint

from config import app, db, Meal

meals_bp = Blueprint('meals', __name__, template_folder='templates')

@app.route('/meals/<int:meal_id>', methods=['DELETE'])
def remove_meal(meal_id):
    """removes a meal from the user's row of DB"""
    meal = db.Q