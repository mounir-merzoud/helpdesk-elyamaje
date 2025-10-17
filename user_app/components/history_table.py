import flet as ft
from ..utils.ui import toast
from .chat_panel import ChatPanel

class HistoryTable(ft.DataTable):
    def __init__(self, page, api, email_field):
        self.page = page
        self.api = api
        self.email_field = email_field

        super().__init__(
            columns=[
                ft.DataColumn(ft.Text("ID")),
                ft.DataColumn(ft.Text("Titre")),
                ft.DataColumn(ft.Text("Statut")),
                ft.DataColumn(ft.Text("Urgence")),
                ft.DataColumn(ft.Text("Date MAJ")),
                ft.DataColumn(ft.Text("Actions")),
            ],
            column_spacing=12,
            heading_row_color=ft.colors.BLUE_50,
            data_row_max_height=56,
        )

    def refresh(self, e=None):
        email = self.email_field.value.strip().lower()
        if not email:
            return False
        try:
            tickets = self.api.get_tickets()
            mine = [t for t in tickets if (t.get("email") or "").lower() == email]
            self.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(t["id"]))),
                        ft.DataCell(ft.Text(t["titre"] or "")),
                        ft.DataCell(ft.Text(t["statut"] or "")),
                        ft.DataCell(ft.Text(t["urgence"] or "")),
                        ft.DataCell(ft.Text(t["date_maj"] or "")),
                        ft.DataCell(ft.Row([ft.TextButton("Chat", on_click=lambda e, tid=t['id']: self._open_chat(tid))])),
                    ]
                ) for t in mine
            ]
            self.page.update()
            return len(mine) > 0
        except Exception as ex:
            toast(self.page, f"⚠️ Erreur historique: {ex}")
            return False

    def _open_chat(self, ticket_id):
        user_email = (self.email_field.value or '').strip()
        chat = ChatPanel(self.page, self.api, ticket_id, user_email)
        dlg = ft.AlertDialog(content=chat, actions=[ft.TextButton("Fermer", on_click=lambda e: setattr(dlg, 'open', False))])
        self.page.dialog = dlg
        dlg.open = True
        chat.refresh_messages()
        self.page.update()
