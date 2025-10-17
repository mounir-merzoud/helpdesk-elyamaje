# admin_app/main.py

import sys, os
sys.path.append(os.path.dirname(__file__))

import flet as ft
from .utils.notifications import toast, notify


from .services.api import TicketAPI
from .services.websocket_listener import start_admin_websocket
from .components.ticket_table import TicketTable
from .components.topbar import TopBar


SERVER_URL = "http://127.0.0.1:8001"
WS_URL     = "ws://127.0.0.1:8001/ws_admin"
STATUSES   = ["À traiter", "En cours", "Résolu"]

def main(page: ft.Page):
    page.title = "Support Elyamaje – ADMIN"
    page.window.width = 980
    page.window.height = 720
    page.theme_mode = "light"

    api = TicketAPI(SERVER_URL)

    statut_filter = ft.Dropdown(
        label="Statut",
        value="Tous",
        options=[ft.dropdown.Option("Tous")] + [ft.dropdown.Option(s) for s in STATUSES],
        width=160,
    )
    search_field = ft.TextField(label="Recherche", width=300, prefix_icon=ft.icons.SEARCH)

    table = TicketTable(page, api, refresh_callback=lambda: refresh_table())

    def refresh_table(e=None):
        try:
            tickets = api.get_tickets()
            if statut_filter.value != "Tous":
                tickets = [t for t in tickets if t["statut"] == statut_filter.value]
            query = (search_field.value or "").lower().strip()
            if query:
                tickets = [
                    t for t in tickets
                    if query in f"{t['titre']} {t['nom']} {t['email']} {t['site']}".lower()
                ]
            table.fill(tickets)
        except Exception as ex:
            toast(page, str(ex))

    statut_filter.on_change = refresh_table
    search_field.on_change = refresh_table

    page.add(
        TopBar("📋 Tableau de bord admin", refresh_table, statut_filter, search_field),
        ft.Container(height=8),
        ft.Container(content=table, expand=True),
    )

    refresh_table()
    start_admin_websocket(page, WS_URL, refresh_table)


ft.app(target=main)
