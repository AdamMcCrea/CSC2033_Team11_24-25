# Team Standards and Conventions


The conventions we agreed on were:

PEP 8 for python code, with maximum line lengths equal to 120 characters, as any fewer would make
the code difficult to read

  
this standard was enforced by:

- black
- flake8
- mypy

We agreed that code should be formatted using these tools at the end of the development cycle

While we did not agree on particular coding standards for HTML, CSS, and Javascript, we agreed to use
the following to format our code:

- Prettier - to ensure that code is consistently formatted and readable for all team members
- htmlhint - to ensure our code is high quality and readable for all team members

details on using these tools can be found in README.md

HTML reports from the tools which allowed for html report generation are included in tests/reports

We also agreed to incorporate these tests in a CI pipeline towards the end of development to ensure any committed code is 
of sufficiently high quality, a log of these tests can be found at https://github.com/newcastleuniversity-computing/CSC2033_Team11_24-25/commits/main/


config files for these tests include:

- pyproject.toml ([here](../pyproject.toml))
- .prettierc ([here](../.prettierrc))
- .mypy.ini ([here](../mypy.ini))
- .pre-commit-config.yaml ([here](../.pre-commit-config.yaml))
- htmlhintrc ([here](../.htmlhintrc))

the CI pipeline can be found [here](../.github/workflows/ci.yml)

# Version Control Workflow

We agreed to split development up into a series of sprints, where we would each implement a feature or page, and add 
unit tests for our individual solutions, verified by the CI pipeline once we added some basic functionality to the website


in each sprint, each team member would be assigned a feature to implement, they would then make a branch in the form:

            <team-member-name>_<feature-being-implemented>

Team members would then complete their feature, including tests, in their branch before creating a pull request to merge
into main, a separate team member would review this pull request and either merge the pull request or leave a comment 
informing the team member what they must do to have their branch merged, referencing whether the CI checks passed and 
whether any conflicts were present

We also agreed to use the commit message template, available [here](../.gitmessage), for all of our git commits to ensure 
commits are concise and descriptive





