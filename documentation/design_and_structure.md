# Design and Structure

the repository is split into a number of packages and directories to handle different parts of the project

- the **'accounts'** package - handles all accounts based functionality, e.g. registering users, logging users in, account page etc.
- the **'meals'** package - handles all meal based functionality, e.g. meal page, leftover and shopping list pages, etc.
- the **'security'** package - handles all security based functionality, displaying the meal page and logger functions
- the **'static'** directory - contains all image and video resources used by the project
- the **'templates'** directory - contains all of the html templates which make up each webpage, and are separated into
subdirectories to relate to different areas of the project
- the **'tests'** directory - contains all unit tests for the project, with subdirectories grouping scripts which test 
similar parts of the program together 


### the root directory contains:

- app.py - script to run the flask app based on configurations in config.py
- config.py - script to define instances used throughout the program (e.g. mail), app configuration information, User and Meal
classes, and the structure of the database, with a function to seed the database with existing meals and admin accounts
- formatting tool config files