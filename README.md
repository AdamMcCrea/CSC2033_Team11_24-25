# CSC2033_Team11_24-25


To run tests, use the following, system tries to access other directory otherwise for some reason

            $env:PYTHONPATH="."; pytest

To run tests and save report

            $env:PYTHONPATH="."; pytest --html="tests/reports/report_$(Get-Date -Format 'yyyymmdd_hhmm').html"

            $env:PYTHONPATH="."; pytest --html="tests/reports/<file_name>.html"

To view report use

            Start-Process <path/to/report>


to use code standards tooling we use:

- black
- flake8
- mypy
- prettier
- htmlhint
- html-validate

to install prettier, htmlhint and html-validate, ensure you have node.js installed from https://nodejs.org/en, then use

        npm install --save-dev prettier htmlhint html-validate


each are ran using:

            black .
            flake8 .
            mypy .
    
            