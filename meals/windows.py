from flask import render_template_string
from flask_sqlalchemy import SQLAlchemy

from config import Meal


class unexpanded_meal_window:
    """represents an unexpanded meal window which expands when the link is clicked to show an overlay"""

    def __init__(self, meal, deleteable):
        self.id = meal.id
        self.meal_name = meal.name
        self.image = meal.image
        self.desc = meal.description
        self.cals = meal.calories
        self.type = meal.type
        self.deleteable = deleteable

    def render(self):
        """returns the code to render the unexpanded window"""
        return render_template_string('''
            <div class="window">
                <h2>{{ self.meal_name }}</h2>
                <img src="{{ url_for('static', filename=self.image) }}" alt="meal image">
                <p>{{ self.desc }}</p>
                {{if self.deleteable }}
                    <a href = ""> DELETE </a>
                {{endif}}
            </div>
        ''', self=self) # Pass self to the template
