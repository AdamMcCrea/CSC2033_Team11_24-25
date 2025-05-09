import logging

from flask import Response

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


def log_user_registration(user, ip: str | None) -> None:  # type: ignore
    """logs when a user registers an account, storing results in a log file"""
    security_logger.info(
        f"User Registration - Email: {user.email}, Role: {user.role}, IP: {ip}"
    )


def log_user_login(user, ip: str | None) -> None:  # type: ignore
    """logs when a user logs into their account, storing results in a log file"""
    security_logger.info(
        f"User Login - Email: {user.email}, Role: {user.role}, IP: {ip}"
    )


def log_invalid_login_attempt(email: str, attempts: int, ip: str | None) -> None:
    """logs when a user fails to log into their account, storing results in a log file"""
    security_logger.info(
        f"Invalid Login Attempt - Email: {email}, Attempts: {attempts}, IP: {ip}"
    )


def log_unauthorized_access(user, url: str, ip: Response) -> None:  # type: ignore
    """logs when a user attemps to access a page they are not allowed to access, storing results in a log file"""
    email = getattr(user, "email", "Unknown")
    role = getattr(user, "role", "Unknown")
    security_logger.info(
        f"Unauthorized Access Attempt - Email: {email}, Role: {role}, URL: {url}, IP: {ip}"
    )
