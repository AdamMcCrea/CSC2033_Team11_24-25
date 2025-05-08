import os
import pytest
from unittest.mock import Mock
from security import security_logger

# Custom test log file path
TEST_LOG_FILE = "tests/security_tests/test_security.log"

# Patch the logger's handler to use the test log file
def setup_module(module):
    # Remove existing handlers
    for handler in security_logger.security_logger.handlers[:]:
        security_logger.security_logger.removeHandler(handler)

    # Create test handler
    test_handler = security_logger.logging.FileHandler(TEST_LOG_FILE)
    test_handler.setLevel(security_logger.logging.INFO)
    formatter = security_logger.logging.Formatter('%(asctime)s - %(message)s')
    test_handler.setFormatter(formatter)
    security_logger.security_logger.addHandler(test_handler)

# Helper to read log contents
def read_log():
    with open(TEST_LOG_FILE, "r") as f:
        return f.read()

# Flush logger output to file immediately
def flush_logger():
    for handler in security_logger.security_logger.handlers:
        handler.flush()

def test_log_user_registration():
    mock_user = Mock()
    mock_user.email = "reg@example.com"
    mock_user.role = "user"
    ip = "1.2.3.4"

    security_logger.log_user_registration(mock_user, ip)
    flush_logger()
    content = read_log()

    assert "User Registration" in content
    assert "reg@example.com" in content
    assert "1.2.3.4" in content

def test_log_user_login():
    mock_user = Mock()
    mock_user.email = "login@example.com"
    mock_user.role = "admin"
    ip = "5.6.7.8"

    security_logger.log_user_login(mock_user, ip)
    flush_logger()
    content = read_log()

    assert "User Login" in content
    assert "login@example.com" in content
    assert "admin" in content

def test_log_invalid_login_attempt():
    email = "hacker@example.com"
    attempts = 3
    ip = "9.9.9.9"

    security_logger.log_invalid_login_attempt(email, attempts, ip)
    flush_logger()
    content = read_log()

    assert "Invalid Login Attempt" in content
    assert "hacker@example.com" in content
    assert "3" in content
    assert "9.9.9.9" in content

def test_log_unauthorized_access_with_anonymous_user():
    # Create a strict mock without any attributes
    mock_user = Mock(spec=[])
    url = "/secure"
    ip = "127.0.0.1"

    security_logger.log_unauthorized_access(mock_user, url, ip)
    flush_logger()
    content = read_log()

    assert "Unauthorized Access Attempt" in content
    assert "Email: Unknown" in content
    assert "Role: Unknown" in content
    assert "/secure" in content
    assert "127.0.0.1" in content
