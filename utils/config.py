"""Test configuration: target sites and public demo accounts.

Nothing here is a real secret: saucedemo credentials and the ReqRes free-tier key
are published by the sites themselves. Real keys go to .env (git-ignored).
"""
import os

BASE_URL = os.getenv("BASE_URL", "https://www.saucedemo.com/")
STANDARD_USER = "standard_user"
LOCKED_OUT_USER = "locked_out_user"
PASSWORD = os.getenv("SAUCE_PASSWORD", "secret_sauce")
HEADLESS = os.getenv("HEADLESS", "1") == "1"
TIMEOUT = 10

API_BASE_URL = os.getenv("API_BASE_URL", "https://reqres.in/api")
API_TIMEOUT = 10

# Product names as they appear in the catalogue.
BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"
BOLT_TSHIRT = "Sauce Labs Bolt T-Shirt"
FLEECE_JACKET = "Sauce Labs Fleece Jacket"
ONESIE = "Sauce Labs Onesie"
