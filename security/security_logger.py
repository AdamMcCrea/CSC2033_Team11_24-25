import logging

from flask import Response

from config import User

# Create a logger
security_logger = logging.getLogger("security_logger")
security_logger.setLevel(logging.INFO)

# Create a file handler
handler = logging.FileHandler("security.log")
handler.setLevel(logging.INFO)

# Create a formatter with date time
formatter = logging.Formatter("%(asctime)s - %(message)s")
handler.setFormatter(formatter)

# Add the handler to the logger
security_logger.addHandler(handler)


# Helper functions
def log_user_registration(user: User, ip: str | None) -> None:
    security_logger.info(
        f"User Registration - Email: {user.email}, Role: {user.role}, IP: {ip}"
    )


def log_user_login(user: User, ip: str | None) -> None:
    security_logger.info(
        f"User Login - Email: {user.email}, Role: {user.role}, IP: {ip}"
    )


def log_invalid_login_attempt(email: str, attempts: int, ip: str | None) -> None:
    security_logger.info(
        f"Invalid Login Attempt - Email: {email}, Attempts: {attempts}, IP: {ip}"
    )


def log_unauthorized_access(user: User, url: str, ip: Response) -> None:
    email = getattr(user, "email", "Unknown")
    role = getattr(user, "role", "Unknown")
    security_logger.info(
        f"Unauthorized Access Attempt - Email: {email}, Role: {role}, URL: {url}, IP: {ip}"
    )
