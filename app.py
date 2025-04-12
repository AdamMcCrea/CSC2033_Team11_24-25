

from flask import render_template

from config import app


@app.route("/")
def index():
    return render_template('home/index.html')


if __name__ == '__main__':
    print(">>Flask is Starting")
    try:
        print(">>Flask Running on http://127.0.0.1:5000/")
        app.run()
        print(">>Flask Stopped")
    except Exception as e:
        print (f">>Flask Crashed {e}")


