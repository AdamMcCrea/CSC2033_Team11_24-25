from flask import render_template_string, url_for
from flask_login import current_user
from flask_sqlalchemy import SQLAlchemy


class unexpanded_meal_window:
    """represents an unexpanded meal window which expands when the link is clicked to show an overlay"""

    def render(self, meal, deleteable):
        """returns the code to add the unexpanded window to the current page, if the window is deleteable,
        i.e. on a page where a user can remove it from their meal list, shows a delete link"""
        meal_name = meal.name
        meal_image = url_for(meal.image)
        meal_cals = meal.calories
        meal_type = meal.type
        meal_desc = meal.description

        # returns code to display window, if deleteable, include a delete link
        if deleteable:
            return f'''
                <div class="window">
                    <h2><a href={meal_name}</h2>
                    <img src="{meal_image}" alt="meal image">
                    <h3> calories: {meal_cals} | {meal_type}
                    <p>{meal_desc}</p>
                    <a href = "{{{{ url_for(meals.remove_meal(self.id)) }}}}"> DELETE </a>
                </div>
            '''
        else:
            return f'''
                <div class="window">
                    <h2><a href={meal_name}</h2>
                    <img src="{meal_image}" alt="meal image">
                    <h3> calories: {meal_cals} | {meal_type}
                    <p>{meal_desc}</p>
                </div>
            '''

    def account_render_all(self):
        """returns the code to add unexpanded windows for all user selected meals to the page"""
        all_windows = ""
        for meal in current_user.meals:
            all_windows = all_windows + "\n\n" + unexpanded_meal_window.render(self, meal, deleteable=True)

    def meal_page_render_all(self):
        """returns the code to add unexpanded windows for all meals to the page"""
        all_windows = ""
        for meal in Meals.query.all:
            all_windows = all_windows + "\n\n" + unexpanded_meal_window.render(self, meal, deleteable=True)

class meal_page_meal_overlay:
    """represents a meal overlay that is shown when clicked, returns the meal page template"""

    def __init__(self, meal):
        self.id = meal.id
        self.meal_name = meal.name
        self.image = meal.image
        self.desc = meal.description
        self.cals = meal.calories
        self.type = meal.type
        self.ingredients = meal.ingredients
        self.joules = meal.kj
        self.fat = meal.fat
        self.carbs = meal.carbs
        self.protein = meal.protein



