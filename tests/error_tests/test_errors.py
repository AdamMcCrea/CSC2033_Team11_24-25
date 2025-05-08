import pytest
from flask import Flask, abort, url_for, render_template
from flask_login import LoginManager

from config import User


@pytest.fixture
def app():
    app = Flask(__name__, template_folder="../../templates")
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "Test"
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["RECAPTCHA_PUBLIC_KEY"] = "test"  # enable CAPTCHA for test
    app.config["RECAPTCHA_PRIVATE_KEY"] = "test"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SERVER_NAME"] = "localhost"
    app.config["APPLICATION_ROOT"] = "/"
    app.config["PREFERRED_URL_SCHEME"] = "http"


    # registering blueprints
    from accounts.views import accounts_bp
    from meals.views import meals_bp

    app.register_blueprint(accounts_bp)
    app.register_blueprint(meals_bp)

    # Initializing LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.route("/raise_error/<code>")
    def raise_error(code):
        abort(int(code))

    # error messages from config
    # Error messages
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(400)
    def not_found_error(error):
        return render_template('errors/400.html'), 400

    @app.errorhandler(401)
    def not_found_error(error):
        return render_template('errors/401.html'), 401

    @app.errorhandler(403)
    def not_found_error(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(405)
    def not_found_error(error):
        return render_template('errors/405.html'), 405

    @app.errorhandler(408)
    def not_found_error(error):
        return render_template('errors/408.html'), 408

    @app.errorhandler(429)
    def not_found_error(error):
        return render_template('errors/429.html'), 429

    @app.errorhandler(500)
    def not_found_error(error):
        return render_template('errors/500.html'), 500

    with app.app_context():
        yield app

"""Create a test client from the Flask app"""
@pytest.fixture
def client(app):
    return app.test_client()


def test_bad_request(client):

    response = client.get(url_for("raise_error", code=400))

    assert response.status_code == 400

    assert b"Bad Request Error (400)"

def test_unauthorised(client):

    response = client.get(url_for("raise_error", code=401))

    assert response.status_code == 401

    assert b"Unauthorised (401)" in response.data

def test_forbidden(client):

    response = client.get(url_for("raise_error", code=403))

    assert response.status_code == 403

    assert b"Forbidden (403)" in response.data

def test_not_found(client):

    response = client.get(url_for("raise_error", code=404))

    assert response.status_code == 404

    assert b"Page Not Found (404)" in response.data

def test_method_not_allowed(client):

    response = client.get(url_for("raise_error", code=405))

    assert response.status_code == 405

    assert b"Method Not Allowed Error (405)" in response.data

def test_timeout(client):
    response = client.get(url_for("raise_error", code=408))

    assert response.status_code == 408

    assert b"Request Timeout (408)" in response.data


def test_too_many_requests(client):
    response = client.get(url_for("raise_error", code=429))

    assert response.status_code == 429

    assert b"Too Many Requests (429)" in response.data

def test_internal_server(client):
    response = client.get(url_for("raise_error", code=500))

    assert response.status_code == 500

    assert b"Internal Server Error (500)" in response.data



