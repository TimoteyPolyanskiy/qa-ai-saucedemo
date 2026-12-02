"""Thin requests wrapper for the ReqRes API with Allure steps and logging."""
import logging
import os

import allure
import requests

from utils.config import API_BASE_URL, API_TIMEOUT

log = logging.getLogger(__name__)


def _api_key():
    # Public free-tier key of ReqRes by default; override via the REQRES_API_KEY env var.
    return os.getenv("REQRES_API_KEY", "reqres-free-v1")


class ApiClient:
    def __init__(self, base_url=API_BASE_URL):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"x-api-key": _api_key()})

    def request(self, method, path, **kwargs):
        url = f"{self.base_url}/{path.lstrip('/')}"
        with allure.step(f"{method} {path}"):
            log.info("%s %s %s", method, url, kwargs.get("json") or kwargs.get("params") or "")
            response = self.session.request(method, url, timeout=API_TIMEOUT, **kwargs)
            log.info("-> %s", response.status_code)
            allure.attach(response.text or "<empty>", name=f"{method} {path} -> {response.status_code}",
                          attachment_type=allure.attachment_type.JSON)
            return response

    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)

    def put(self, path, **kwargs):
        return self.request("PUT", path, **kwargs)

    def patch(self, path, **kwargs):
        return self.request("PATCH", path, **kwargs)

    def delete(self, path, **kwargs):
        return self.request("DELETE", path, **kwargs)
