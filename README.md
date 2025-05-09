# CSC2033_Team11_24-25


### This repository contains a meal planner application programmed using python flask

Requirements to run:

- python 3.8+, although the project is designed to work with python 3.11
- dependencies included in requirements.txt

### To install dependencies:

simply run the following:

            pip install -r requirements.txt

### To run:

to run this application run the following:

            flask run

or alternatively, run the **'app.py'** script

You may want to seed the database before you run this application to add admin users and meals by running:

            flask seed

**Warning:** seeding the database will remove any accounts you have added, essentially resetting it to default

### To run tests:

To run all unit tests, use the following:

            $env:PYTHONPATH="."; pytest


HTML test reports from the most recent unit tests and some code standards tests are available in tests/reports, to view 
a report run the following:

            Start-Process <path/to/report>


To adhere to PEP 8 code standards, and to ensure valid and readable code, we used the following code standards tools:

- black
- flake8
- mypy
- prettier
- htmlhint

prettier and htmlhint must be installed via node.js (https://nodejs.org/en), please run the following to install them

to install prettier, htmlhint, ensure you have node.js installed from https://nodejs.org/en, then use

        npm install --save-dev prettier htmlhint

or alternatively, run the following to test all code standards:
        
        pre-commit run --all-files


individual tests are run using the following respectively:

        black .
        flake8 .
        mypy.
        npx prettier --write
        npx htmlhint

### Mapping Criteria
| **Criteria**                                 | **Where to Find It (File Paths, Links, or Explanations)**                                                                                                                                                                                                     |
|----------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Team Standards: Cohesion**                 | details can be found [here](documentation/team_standards.md)                                                                                                                                                                                                  |
| **Team Standards: Documentation**            | project documentation can be found in README.md, and in comments throughout the repository                                                                                                                                                                    |
| **Team Standards: Version Control Workflow** | details can be found [here](documentation/team_standards.md), please also see the repository below for further information                                                                                                                                    |
| **Design & Structure**                       | details can be found [here](documentation/design_and_structure.md)                                                                                                                                                                                            |
| **GUI: Clever and Interesting Design**       | details can be found at [gui_screenshots](gui_screenshots)                                                                                                                                                                                                    |
| **Testing Documentation**                    | see tests/reports/unit_test_reports for unit test test reports, see tests/reports for more general reports on styling. See commits to main at https://github.com/newcastleuniversity-computing/CSC2033_Team11_24-25 for automated unit and formatting testing |
| **Functionality and Features**               | details can be found [here](documentation/functionality_and_features.md)                                                                                                                                                                                      |
| **Contribution Matrix**                      | details can be found [here](documentation/Contribution Matrix.pdf)                                                                                                                                                                                            |
### Repository URL:
https://github.com/newcastleuniversity-computing/CSC2033_Team11_24-25