from flask import Blueprint, jsonify
from flask_login import current_user

from config import app, db, Meal

meals_bp = Blueprint('meals', __name__, url_prefix="/meals", template_folder='templates')

@app.route('/meals/<int:meal_id>', methods=['DELETE'])
def remove_meal(meal_id):
    """removes a meal from the user's row of DB if it exists and is in the user's meal list"""
    meal = Meal.query.filter_by(id=meal_id).first()


    if meal and meal in current_user.meals:
        current_user.meals.remove(meal)
        db.session.commit()
        return jsonify({"message": "Meal Successfully Removed"}), 200

    elif meal in current_user.meals:
        return jsonify({"message": "Meal Not Selected"}), 500

    else:
        return jsonify({"message": "Meal Not Found"}), 404

@app.route('/meals/<int:meal_id>', methods=["POST"])
def add_meal(meal_id):
    """adds a meal to the current user's meal list if it exists"""
    meal = Meal.query.filter_by(id=meal_id).first()

    if meal:
        current_user.meals.append(meal)
        db.session.commit()
        return jsonify({"message": "Meal Added"}), 200

    else:
        return jsonify({"message": "Meal Not Found"}), 404