from config import app
from flask import Flask, render_template, request, jsonify, session
from flask_mail import Mail, Message
from twilio.rest import Client
from config import User
import pyotp

app = Flask(__name__)
app.config.from_object(app)
mail = Mail(app)

# Generate OTP function
def generate_otp():
    return pyotp.random_base32()

@app.route('/')
def index():
    return render_template('start.html')

#Send email MFA route
@app.route('/send_email_mfa', methods=['POST'])
def send_email_mfa():
    email=request.form.get('email')
    otp = generate_otp()
    session['otp'] = otp

    # Email sending
    msg = Message("Your MFA Code ", recipients=[email])
    msg.body = f"Your one-time password is : {otp}"
    mail.send(msg)

    return jsonify({"message": "MFA email sent successfully."}), 200

#Verify Email MFA Route
@app.route('/verify_email_mfa', methods=['POST'])
def verify_email_mfa():
    otp_entered = request.form.get('otp')

    if otp_entered == session.get('otp'):
        return jsonify({"message": "MFA success"}), 200
    else:
        return jsonify({"message": "Invalid OTP"}), 400

#Send SMS MFA route
def send_SMS(mfa_code, phone_number):
    client = Client(app.config['TWILIO_ACCOUNT_SID'], app.config['TWILIO_AUTH_TOKEN'])
    message = client.messages.create(
        body=f"Your MFA code is: {mfa_code}",
        from_=app.config['TWILIO_PHONE_NUMBER'],
        to=phone_number
    )
    return message.sid

@app.route('/send_sms_mfa', methods=['POST'])
def send_sms_mfa():
    phone_number = request.form.get('phone_number')
    otp = generate_otp()
    session['otp'] = otp

    #Send SMS with Twilio
    send_SMS(otp, phone_number)

    return jsonify({"message", "MFA SMS sent successfully."}), 200

#Verify SMS route
@app.route('/verify_sms_mfa', methods=['POST'])
def verify_sms_mfa():
    otp_entered = request.form.get('otp')

    if otp_entered == session.get('otp'):
        return jsonify({"message", "MFA successful"}), 200
    else:
        return jsonify({"message", "Invalid OTP"}), 400

if __name__ == '__main__':
    app.run()

    #test

