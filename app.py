

from flask import render_template, session

from config import app


@app.route("/")
def index():
    return render_template('home/index.html')


if __name__ == '__main__':
    print(">>>Flask running on http://127.0.0.1:5000/")
    app.run()



