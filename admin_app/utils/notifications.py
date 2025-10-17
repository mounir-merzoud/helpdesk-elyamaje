# admin_app/utils/notifications.py

import flet as ft
from plyer import notification

def toast(page: ft.Page, msg: str):
    sb = ft.SnackBar(ft.Text(msg))
    page.overlay.append(sb)
    sb.open = True
    page.update()

def notify(title: str, body: str):
    try:
        notification.notify(title=title, message=body, app_name="Support Elyamaje", timeout=6)
    except Exception as e:
        print(f"[WARN] Notification non envoyée: {e}")
