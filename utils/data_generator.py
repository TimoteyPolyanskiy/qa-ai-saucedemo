"""Helpers that generate random test data."""
import random
import string


def random_string(length=8):
    return "".join(random.choices(string.ascii_lowercase, k=length))


def random_email():
    return f"{random_string()}@example.com"


def random_customer():
    """Shipping data for the checkout form."""
    return {
        "first_name": random_string(6).capitalize(),
        "last_name": random_string(8).capitalize(),
        "postal_code": "".join(random.choices(string.digits, k=5)),
    }
