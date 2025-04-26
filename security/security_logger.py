import logging

# Create a logger
security_logger = logging.getLogger('security_logger')
security_logger.setLevel(logging.INFO)

# Create a file handler
handler = logging.FileHandler('security.log')
handler.setLevel(logging.INFO)

# Create a formatter with date time
formatter = logging.Formatter('%(asctime)s - %(message)s')
handler.setFormatter(formatter)

# Add the handler to the logger
security_logger.addHandler(handler)

# Helper functions
def log_user_registration(user, ip):
    security_logger.info(f"User Registration - Email: {user.email}, Role: {user.role}, IP: {ip}")

def log_user_login(user, ip):
    security_logger.info(f"User Login - Email: {user.email}, Role: {user.role}, IP: {ip}")

def log_invalid_login_attempt(email, attempts, ip):
    security_logger.info(f"Invalid Login Attempt - Email: {email}, Attempts: {attempts}, IP: {ip}")

def log_unauthorized_access(user, url, ip):
    if user.is_authenticated:
        security_logger.info(f"Unauthorized Access Attempt - Email: {user.email}, Role: {user.role}, URL: {url}, IP: {ip}")
    else:
        security_logger.info(f"Unauthorized Access Attempt - Anonymous User, URL: {url}, IP: {ip}")