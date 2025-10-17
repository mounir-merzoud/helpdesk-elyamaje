# user_app/main.py
import flet as ft
from models import SITES, URGENCES
from .components.profile_card import build_profile_fields
from .components.history_table import HistoryTable
from .components.ticket_form import TicketForm
from .services.api import TicketAPI
from .services.websocket_listener import start_user_websocket

SERVER_URL = "http://127.0.0.1:8001"
WS_BASE = "ws://127.0.0.1:8001/ws_user"


def main(page: ft.Page):
    page.title = "Support Elyamaje – USER"
    page.window.width = 980
    page.window.height = 720
    page.theme_mode = "light"

    api = TicketAPI(SERVER_URL)

    # profile fields
    name_field, email_field, site_field = build_profile_fields(SITES)

    # history table (reads tickets for the provided email)
    history = HistoryTable(page, api, email_field)
    no_tickets_label = ft.Text("", color=ft.colors.GREY)

    def refresh_history(e=None):
        has = history.refresh()
        if has:
            no_tickets_label.value = ""
        else:
            if (email_field.value or '').strip():
                no_tickets_label.value = "Aucun ticket trouvé pour cet email."
            else:
                no_tickets_label.value = "Veuillez renseigner votre email pour voir vos tickets."
        page.update()

    # ticket form component (uses build_profile_fields values)
    ticket_form = TicketForm(page, api, name_field, email_field, site_field, URGENCES, refresh_history)

    page.add(
        ft.Row([
            ft.Column([name_field, email_field, site_field, ft.Container(height=8), ticket_form, no_tickets_label], spacing=10),
            ft.VerticalDivider(width=1),
            ft.Column([ft.Text("Mes tickets", weight=ft.FontWeight.BOLD), history], expand=True),
        ], expand=True),
    )
    # refresh history on startup (if email present)
    refresh_history()

    # websocket: start only when we have an email (either now or once user enters it)
    started = {'ok': False}

    def start_ws_for_email():
        if started['ok']:
            return
        email = (email_field.value or '').strip()
        if not email:
            return

        def on_ws_message(msg):
            try:
                import json
                data = json.loads(msg) if msg else {}
                event = data.get('event')
                if event == 'new_message':
                    refresh_history()
                    try:
                        from .utils.ui import toast
                        toast(page, "💬 Nouveau message sur votre ticket")
                    except Exception:
                        pass
            except Exception:
                refresh_history()

        try:
            start_user_websocket(email, WS_BASE, on_ws_message)
            started['ok'] = True
        except Exception:
            pass

    # attempt immediate start
    start_ws_for_email()

    # if no email yet, start websocket once user fills the email field
    def _on_email_change(e=None):
        start_ws_for_email()

    email_field.on_change = _on_email_change


ft.app(target=main)
