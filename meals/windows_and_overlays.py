from flask import render_template_string, url_for
from flask_login import current_user
from flask_sqlalchemy import SQLAlchemy

import meals


class unexpanded_meal_window:
    """
    represents an unexpanded meal window which expands when the link is clicked to show an overlay

    to add meal windows to a template, simply use:

        {{ unexpanded_meal_window.**_render_all() }}

        where ** is either 'account' or 'meal_page' depending on where the window is needed
    """

    def _render(self, meal, deleteable):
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
            ''', 200

    def account_render_all(self):
        """returns the HTML code to add unexpanded windows for all user selected meals to the page"""
        all_windows = ""
        for meal in current_user.meals:
            all_windows = all_windows + "\n\n" + unexpanded_meal_window._render(self, meal, deleteable=True)

        return all_windows, 200

    def meal_page_render_all(self):
        """returns the HTML code to add unexpanded windows for all meals to the page"""
        all_windows = ""
        for meal in Meals.query.all:
            all_windows = all_windows + "\n\n" + unexpanded_meal_window._render(self, meal, deleteable=True)

        return all_windows, 200

class meal_overlay:
    """
    represents a meal overlay that is shown when clicked, returns the meal page template
    """

    def __init__(self, meal, addable):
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

        # represents if a meal can be added to a meal list
        self.addable = addable

    def render_css(self):
        """Generates the css for the overlay"""
        return '''
        <style>
            /* Overlay Styles */
            .overlay {
                position: fixed; /* Stay in place */
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background-color: rgba(0, 0, 0, 0.5); /* Semi-transparent black */
                display: none; /* Hidden by default */
                justify-content: center; /* Center horizontally */
                align-items: center; /* Center vertically */
                z-index: 1; /* Place on top of other content */
            }

            /* Overlay Content Styles */
            .overlay-content {
                background-color: white;
                padding: 20px;
                border-radius: 5px;
                width: 80%; /* Adjust as needed */
                max-width: 600px; /* Maximum width */
                position: relative; /* For close button positioning */
            }

            /* Close Button Styles */
            .close-button {
                position: absolute;
                top: 10px;
                right: 10px;
                cursor: pointer;
                font-size: 20px;
            }
        </style>
        '''

    def render_overlay(self):
        """returns HTML code to overlay the meal"""

        add_link = ""
        if self.addable:
            add_link = f"<a href = {url_for("meals.add_meal", meal_id=self.id)}> Add Meal </a>"

        return f'''
                    <div id="meal-overlay" class="overlay">
                        <div class="overlay-content">
                            <span class="close-button">&times;</span>
                        <div style="display: flex; justify-content: space-between;">
                            <div style="width: 48%;">
                                <h2>{self.meal_name}</h2>
                                <img src="{url_for(self.image)}" alt="Overlay Image" style="max-width: 100%;">
                                <p>{self.desc}</p>
                            </div>
                            <div style="width: 48%;">
                                <h3> Nutritional Information </h3>
                                <table>
                                    <tr>
                                        <td>Energy (kcal)</td>
                                        <td>{self.cals}</td>
                                    </tr
                                    <tr>
                                        <td>Energy (kJ)</td>
                                        <td>{self.joules}</td>
                                    </tr
                                    <tr>
                                        <td>Fat (g)</td>
                                        <td>{self.fat}</td>
                                    </tr
                                    <tr>
                                        <td>Carbohydrates (g)</td>
                                        <td>{self.carbs}</td>
                                    </tr
                                    <tr>
                                        <td>Protein (g)</td>
                                        <td>{self.protein}</td>
                                    </tr
                                <p>Ingredients: <br> {self.ingredients}</p>
                                <br>
                                <br>
                                {add_link}
                                
                            </div>
                        </div>
                        </div>
                    </div>

                    <script>
                        const overlay = document.getElementById('meal-overlay');
                        const closeButton = document.querySelector('close-button');

                        closeButton.addEventListener('click', () => {{
                                                                    overlay.style.display = 'none'; // Hide
                                                                    the
                                                                    overlay
                                                                    }});

                        // Close the overlay when clicking outside the content area
                        window.addEventListener('click', (event) => {{
                                                                    if (event.target === overlay) {{
                                                                    overlay.style.display = 'none';
                                                                    }} }});
                    </script>
                '''







