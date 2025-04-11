from flask import render_template_string
from flask_sqlalchemy import SQLAlchemy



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
        """returns the code to render the unexpanded window, if the window is deleteable,
        i.e. on a page where a user can remove it from their meal list, shows a delete link"""
        return render_template_string('''
            <div class="window">
                <h2>{{ self.meal_name }}</h2>
                <img src="{{ url_for('static', filename=self.image) }}" alt="meal image">
                <h3> calories: {{ self.calories }} | {{ meal.type }}
                <p>{{ self.desc }}</p>
                {{if self.deleteable }}
                    <a href = "url_for(meals.remove_meal(self.id))"> DELETE </a>
                {{endif}}
            </div>
        ''', self=self) # Pass self to the template
