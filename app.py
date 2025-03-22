from config import app
from flask import Flask, render_template, request, jsonify, session
from flask_mail import Mail, Message
from twilio.rest import Client
from config import User, mail
import pyotp

@app.route('/')
def index():
    return render_template('start.html')

if __name__ == '__main__':
    app.run()

    #test

