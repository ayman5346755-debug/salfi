#!/usr/bin/env python3
"""Sends one FCM notification to the app's topic when new products land in catalog.json.

A new product may carry its own wording:
  notify_title  (optional) - exact notification title
  notify_body   (required for custom text) - exact notification body
When the first new product with notify_body is found, that text is sent as written;
otherwise the message is built automatically from the product name and price.
"""
import json
import os
import subprocess
import sys

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

TOPIC = "new_products"
CHANNEL = "salfi_new_products"


def previous_catalog():
    try:
        out = subprocess.run(
            ["git", "show", "HEAD~1:catalog.json"],
            capture_output=True, text=True, check=True,
        ).stdout
        return json.loads(out)
    except Exception:
        return None


def price_text(product, currency):
    try:
        value = float(product.get("price") or 0)
    except (TypeError, ValueError):
        return ""
    if value <= 0:
        return ""
    shown = f"{value:,.0f}" if value == int(value) else f"{value:,.2f}"
    return f"{shown} {currency}"


def default_title(count):
    if count == 1:
        return "منتج جديد في سلفي"
    return f"{count} منتجات جديدة في سلفي"


def automatic_body(products, currency):
    lines = []
    for product in products[:3]:
        price = price_text(product, currency)
        name = product.get("name", "")
        lines.append(f"{name} - {price}" if price else name)
    if len(products) > 3:
        lines.append(f"و{len(products) - 3} غيرهم")
    return "\n".join(lines)


def custom_message(products):
    """First new product that carries its own notification text, if any."""
    for product in products:
        body = (product.get("notify_body") or "").strip()
        if body:
            title = (product.get("notify_title") or "").strip()
            return title, body
    return None, None


def main():
    raw_key = os.environ.get("FCM_SERVICE_ACCOUNT", "").strip()
    if not raw_key:
        print("FCM_SERVICE_ACCOUNT is empty; nothing sent")
        return 0
    key_info = json.loads(raw_key)

    with open("catalog.json", encoding="utf-8") as fh:
        current = json.load(fh)

    previous = previous_catalog()
    if previous is None:
        print("no previous catalog in this push; first publish, nothing to send")
        return 0

    old_ids = {p.get("id") for p in previous.get("products", [])}
    new_products = [p for p in current.get("products", []) if p.get("id") not in old_ids]
    if not new_products:
        print("no new products in this push")
        return 0

    currency = (current.get("shop") or {}).get("currency", "د.ل")

    custom_title, custom_body = custom_message(new_products)
    if custom_body:
        title = custom_title or default_title(len(new_products))
        body = custom_body
        print("using the product's own notification text")
    else:
        title = default_title(len(new_products))
        body = automatic_body(new_products, currency)

    creds = service_account.Credentials.from_service_account_info(
        key_info, scopes=["https://www.googleapis.com/auth/firebase.messaging"]
    )
    creds.refresh(Request())

    payload = {
        "message": {
            "topic": TOPIC,
            "notification": {"title": title, "body": body},
            "data": {"product_id": new_products[0].get("id", "") if len(new_products) == 1 else ""},
            "android": {
                "priority": "HIGH",
                "notification": {
                    "channel_id": CHANNEL,
                    "icon": "ic_notify",
                    "color": "#EA580C",
                    "sound": "default",
                },
            },
        }
    }
    url = f"https://fcm.googleapis.com/v1/projects/{key_info['project_id']}/messages:send"
    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {creds.token}"},
        json=payload,
        timeout=30,
    )
    print(response.status_code, response.text[:500])
    return 0 if response.status_code == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
