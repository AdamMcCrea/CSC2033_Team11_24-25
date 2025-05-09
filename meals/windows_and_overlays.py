from flask import url_for
from flask_login import current_user

from config import Meal
from meals.helpers import meals_by_preference


class unexpanded_meal_window:
    """
    represents an unexpanded meal window which expands when the link is clicked to show an overlay

    to add meal windows to a template, simply use:

        {{ unexpanded_meal_window.**_render_all() }}

        where ** is either 'account' or 'meal_page' depending on where the window is needed
    """

    def _render(self, meal: Meal, deleteable: bool) -> str:
        """returns the code to add the unexpanded window to the current page, if the window is deleteable,
        i.e. on a page where a user can remove it from their meal list, shows a delete link
        """
        meal_name = meal.name
        meal_image = meal.image
        meal_cals = meal.kcal
        meal_joules = meal.kJ
        meal_fat = meal.fat
        meal_carbs = meal.carbohydrates
        meal_protein = meal.protein
        meal_type = meal.type.value
        meal_desc = meal.description
        meal_ingredients = meal.ingredients
        meal_pdf = meal.cook_steps
        meal_video = meal.video

        # returns code to display window, if deleteable, include a delete link
        # flake8: noqa
        if meal_video:
            if deleteable:
                return f"""
                    <div class="window" name="meal {meal.id}">
                        <h2><a href="javascript:void(0)" style="color: blue;" onclick="showOverlay('{meal.id}', '{meal_name}', '{ url_for('static', filename=meal_image)}', '{meal_cals}', '{meal_joules}', '{meal_fat}', '{meal_carbs}', '{meal_protein}', '{meal_type}', '{meal_desc}', '{meal_ingredients}', '{url_for('static', filename=meal_pdf)}', '{url_for('static', filename=meal_video)}')">{meal_name} </a></h2> 
                        <img src="{ url_for('static', filename=meal_image)}" class='meal-image' alt="meal image">
                        <h3>calories: {meal_cals} | {meal_type} | {meal.preference.value} </h3>
                        <p>{meal_desc}</p>
                        <a href = "{url_for('meals.remove_meal', meal_id = meal.id)}">DELETE</a>
                    </div>
                """
            else:
                return f"""
                    <div class="window" name="meal {meal.id}">
                        <h2><a href="javascript:void(0)" style="color: blue;" onclick="showOverlay('{meal.id}', '{meal_name}', '{ url_for('static', filename=meal_image)}', '{meal_cals}', '{meal_joules}', '{meal_fat}', '{meal_carbs}', '{meal_protein}', '{meal_type}', '{meal_desc}', '{meal_ingredients}', '{ url_for('static', filename=meal_pdf)}', '{url_for('static', filename=meal_video)}')">{meal_name} </a></h2>
                        <img src="{ url_for('static', filename=meal_image)}" class='meal-image' alt="meal image">
                        <h3>Calories: {meal_cals} | {meal_type} | {meal.preference.value}</h3>
                        <p>{meal_desc}</p>
                    </div>
                """

        else:
            if deleteable:
                return f"""
                    <div class="window" name="meal {meal.id}">
                        <h2><a href="javascript:void(0)" style="color: blue;" onclick="showOverlay('{meal.id}', '{meal_name}', '{url_for('static', filename=meal_image)}', '{meal_cals}', '{meal_joules}', '{meal_fat}', '{meal_carbs}', '{meal_protein}', '{meal_type}', '{meal_desc}', '{meal_ingredients}', '{url_for('static', filename=meal_pdf)}', '')">{meal_name} </a></h2>
                        <img src="{url_for('static', filename=meal_image)}" class='meal-image' alt="meal image">
                        <h3>calories: {meal_cals} | {meal_type} | {meal.preference.value} </h3>
                        <p>{meal_desc}</p>
                        <a href = "{url_for('meals.remove_meal', meal_id=meal.id)}">DELETE</a>
                    </div>
                """
            else:
                return f"""
                    <div class="window" name="meal {meal.id}">
                        <h2><a href="javascript:void(0)" style="color: blue;" onclick="showOverlay('{meal.id}', '{meal_name}', '{ url_for('static', filename=meal_image)}', '{meal_cals}', '{meal_joules}', '{meal_fat}', '{meal_carbs}', '{meal_protein}', '{meal_type}', '{meal_desc}', '{meal_ingredients}', '{ url_for('static', filename=meal_pdf)}', '')">{meal_name} </a></h2>
                        <img src="{ url_for('static', filename=meal_image)}" class='meal-image' alt="meal image">
                        <h3>Calories: {meal_cals} | {meal_type} | {meal.preference.value}</h3>
                        <p>{meal_desc}</p>
                    </div>
                """

    def acc_page_render_all(self) -> str:
        """returns the HTML code to add unexpanded windows for all user selected meals to the page"""
        all_windows = ""
        for meal in current_user.current_meals:
            all_windows = (
                all_windows
                + "\n\n"
                + unexpanded_meal_window._render(self, meal, deleteable=True)
            )

        return all_windows

    def meal_page_render_all(self) -> str:
        """returns the HTML code to add unexpanded windows for all meals to the page"""
        all_windows = ""
        ordered_meals = meals_by_preference(current_user.preference)
        for meal in ordered_meals:
            all_windows = (
                all_windows
                + "\n\n"
                + unexpanded_meal_window._render(self, meal, deleteable=False)
            )

        return all_windows

    def meal_page_render_search(self, search: str) -> str | None:
        """returns the html code to add all unexpanded windows for meals that match a user's search"""
        all_windows = ""
        all_meals = Meal.query.all()
        ordered_meals = []

        for meal in all_meals:
            if search in meal.name:
                ordered_meals.append(meal)

        if len(ordered_meals) > 0:
            for meal in ordered_meals:
                all_windows = (
                    all_windows
                    + "\n\n"
                    + unexpanded_meal_window._render(self, meal, deleteable=False)
                )

            return all_windows

        else:
            return None


class meal_overlay:
    """
    represents a meal overlay that is shown when clicked, returns the meal page template
    """

    def __init__(self, meal: Meal, addable: bool):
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

    def overlay_func(self) -> str:
        """returns JS function for dynamically rendering the overlay code"""
        return """
        <script>
            function showOverlay(mealId, mealName, mealImage, mealCals, mealJoules, mealType, mealDesc, mealIngredients, mealPdf, mealVideo) {
                // Set the content dynamically
                document.querySelector('#meal-overlay .overlay-content h2').innerText = mealName;
                document.querySelector('#meal-overlay img').src = mealImage;
                document.querySelector('#meal-overlay p').innerText = mealDesc;

                // Nutritional information
                const nutritionTable = document.querySelector('#meal-overlay table');
                nutritionTable.innerHTML = `
                    <tr><td>Energy (kcal)</td><td>${mealCals}</td></tr>
                    <tr><td>Energy (kJ)</td><td>${mealJoules}</td></tr>
                    <tr><td>Fat (g)</td><td>${mealType}</td></tr> 
                    <tr><td>Carbohydrates (g)</td><td>${mealCals}</td></tr>
                    <tr><td>Protein (g)</td><td>${mealType}</td></tr>
                `;
                document.querySelector('#meal-overlay .ingredients').innerText = mealIngredients;
                document.getElementById("add-meal").href = "{{ url_for("meals.add_meal", meal_id=self.id) }}"

                    // Set cooking steps button behavior
                    const pdfButton = document.getElementById("view-pdf");
                    pdfButton.onclick = () => {
                        window.open(mealPdf, '_blank');
                    };

                    // Set cooking video button behaviour, hides if there is no video
                        const videoButton = document.getElementById("view-video");
                        if (mealVideo) {
                            videoButton.style.display = 'inline-block';
                            videoButton.onclick = () => window.open(mealVideo, '_blank');
                        } else {
                            videoButton.style.display = 'none';
                        }




                // Display the overlay
                document.getElementById('meal-overlay').style.display = 'block';
            }

            // Close the overlay when clicking the close button
            const overlay = document.getElementById('meal-overlay');
            const closeButton = document.querySelector('.close-button');

            closeButton.addEventListener('click', () => {
                overlay.style.display = 'none'; 
            });

            // Close the overlay when clicking outside the content area
            window.addEventListener('click', (event) => {
                if (event.target === overlay) {
                    overlay.style.display = 'none';
                }
            });
        </script>





        """

    def render_overlay(self) -> str:
        """returns HTML container to render the meal overlay"""

        add_link = ""
        if self.addable:
            add_link = (
                f"<a href = {url_for('meals.add_meal', meal_id=self.id)}> Add Meal </a>"
            )

        return f"""
                    <div id="meal-overlay" class="overlay">
                        <div class="overlay-content">
                            <span class="close-button">&times;</span>
                            <div style="display: flex; justify-content: space-between;">
                                <div style="width: 48%;">
                                    <h2></h2> 
                                    <img src="" alt="Overlay Image" style="max-width: 100%;">
                                    <p></p>
                                </div>
                                <div style="width: 48%;">
                                    <h3> Nutritional Information </h3>
                                    <table>

                                    </table>
                                    <p>Ingredients: <br> <span class="ingredients"></span></p>
                                    <a id="add-meal" href=""> Add Meal </a>

                                    <button id="view-pdf" style="margin-top:10px;">View Cooking Steps</button>

                                    <button id="view-video" style="margin-top: 10px; display: none;">Watch Cooking Video</button>

                                </div>
                            </div>
                        </div>
                    </div>

                """
