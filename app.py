

from flask import render_template

from config import app


@app.route('/')
def index():
    return render_template('start.html')


if __name__ == '__main__':
    app.run()


