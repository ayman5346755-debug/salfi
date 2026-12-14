#!/usr/bin/env python3
"""Sends one FCM notification to the app's topic when the shop publishes something.

Two sources:
  notify.json  (repo root) - a free announcement: {"title", "body", "id"}
                title and body are sent exactly as written; the id stops a repeat.
  catalog.json - new products. A product may carry notify_title / notify_body and
                that text is used verbatim; otherwise the message is built from the
                product name and price.
Nothing is sent when nothing changed.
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
DEFAULT_ANNOUNCEMENT_TITLE = "إشعار من سلفي"
SENT_FILE = "notify-sent.txt"


def git_show(path):
    try:
        out = subprocess.run(
            ["git", "show", f"HEAD~1:{path}"],
            capture_output=True, text=True, check=True,
        ).stdout
        return json.loads(out)
    except Exception:
        return None


def previous_catalog():
    return git_show("catalog.json")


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


def last_sent_id():
    try:
        with open(SENT_FILE, encoding="utf-8") as fh:
            return fh.read().strip()
    except Exception:
        return ""


def announcement():
    """The announcement to send, or None when there is nothing new to say."""
    try:
        with open("notify.json", encoding="utf-8") as fh:
            current = json.load(fh)
    except Exception:
        return None
    if not isinstance(current, dict):
        return None

    ident = str(current.get("id") or "").strip()
    body = str(current.get("body") or "").strip()
    if not body:
        print("notify.json has no body; nothing sent")
        return None

    previous = git_show("notify.json")
    previous_id = str((previous or {}).get("id") or "").strip()
    if ident and ident == previous_id:
        print(f"notify.json id {ident} is unchanged in this push; nothing sent")
        return None
    if ident and ident == last_sent_id():
        print(f"notify.json id {ident} was already sent; nothing sent")
        return None

    title = str(current.get("title") or "").strip() or DEFAULT_ANNOUNCEMENT_TITLE
    return title, body, ident


def send(title, body, product_id=""):
    raw_key = os.environ.get("FCM_SERVICE_ACCOUNT", "").strip()
    if not raw_key:
        print("FCM_SERVICE_ACCOUNT is empty; nothing sent")
        return 0
    key_info = json.loads(raw_key)

    creds = service_account.Credentials.from_service_account_info(
        key_info, scopes=["https://www.googleapis.com/auth/firebase.messaging"]
    )
    creds.refresh(Request())

    payload = {
        "message": {
            "topic": TOPIC,
            "notification": {"title": title, "body": body},
            "data": {"product_id": product_id},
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


def main():
    ann = announcement()
    if ann:
        title, body, ident = ann
        print(f"announcement {ident or '(no id)'}: sending as written")
        rc = send(title, body)
        if rc == 0 and ident:
            with open(SENT_FILE, "w", encoding="utf-8") as fh:
                fh.write(ident + "\n")
        return rc

    try:
        with open("catalog.json", encoding="utf-8") as fh:
            current = json.load(fh)
    except Exception:
        print("no catalog.json; nothing sent")
        return 0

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

    product_id = new_products[0].get("id", "") if len(new_products) == 1 else ""
    return send(title, body, product_id)


if __name__ == "__main__":
    sys.exit(main())
