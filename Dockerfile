# Isolated environment for the whole suite: Python + Chromium + chromedriver.
FROM python:3.13-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium chromium-driver \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

ENV HEADLESS=1 \
    HOME=/tmp
# Allure results go to /app/reports/allure-results (mount ./reports to keep them).
CMD ["sh", "-c", "pytest && behave"]
