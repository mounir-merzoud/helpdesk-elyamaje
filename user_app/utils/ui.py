# user_app/utils/ui.py
import flet as ft

def toast(page: ft.Page, msg: str):
    sb = ft.SnackBar(ft.Text(msg))
    page.overlay.append(sb)
    sb.open = True
    page.update()
