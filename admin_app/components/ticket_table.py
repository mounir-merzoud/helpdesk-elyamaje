# admin_app/components/ticket_table.py
import flet as ft
from ..utils.notifications import toast
from ..services.api import TicketAPI
from .chat_panel import ChatPanel

class TicketTable(ft.DataTable):
    """Composant DataTable des tickets (avec actions de mise à jour)"""

    def __init__(self, page: ft.Page, api: TicketAPI, refresh_callback):
        self.page = page
        self.api = api
        self.refresh_callback = refresh_callback

        # ⚙️ Définition des colonnes au moment de l’appel du parent
        columns = [
            ft.DataColumn(ft.Text("ID")),
            ft.DataColumn(ft.Text("Titre")),
            ft.DataColumn(ft.Text("Nom")),
            ft.DataColumn(ft.Text("Email")),
            ft.DataColumn(ft.Text("Site")),
            ft.DataColumn(ft.Text("Urgence")),
            ft.DataColumn(ft.Text("Statut")),
            ft.DataColumn(ft.Text("Créé")),
            ft.DataColumn(ft.Text("MAJ")),
            ft.DataColumn(ft.Text("Actions")),
        ]

        # ✅ Appel du constructeur parent avec les colonnes
        super().__init__(
            columns=columns,
            column_spacing=10,
            heading_row_color=ft.colors.BLUE_50,
            data_row_max_height=64,
        )

        self.rows = []

    def fill(self, tickets):
        """Remplit le tableau avec les tickets"""
        self.rows.clear()

        for t in tickets:
            actions = self._make_actions(t["id"], t["statut"])
            self.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(t["id"]))),
                        ft.DataCell(ft.Text(t["titre"] or "")),
                        ft.DataCell(ft.Text(t["nom"] or "")),
                        ft.DataCell(ft.Text(t["email"] or "")),
                        ft.DataCell(ft.Text(t["site"] or "")),
                        ft.DataCell(ft.Text(t["urgence"] or "")),
                        ft.DataCell(ft.Text(t["statut"] or "")),
                        ft.DataCell(ft.Text(t["date_creation"] or "")),
                        ft.DataCell(ft.Text(t["date_maj"] or "")),
                        ft.DataCell(actions),
                    ]
                )
            )

        self.page.update()

    def _make_actions(self, ticket_id, status):
        """Crée les boutons d’action selon le statut"""
        btns = []
        if status == "À traiter":
            btns.append(
                ft.TextButton("Démarrer", on_click=lambda e: self._update_status(ticket_id, "En cours"))
            )
        if status in ("À traiter", "En cours"):
            btns.append(
                ft.ElevatedButton("Résoudre", on_click=lambda e: self._update_status(ticket_id, "Résolu"))
            )
        # open chat button
        btns.append(
            ft.TextButton("Chat", on_click=lambda e: self._open_chat(ticket_id))
        )
        return ft.Row(btns, spacing=6, wrap=True)

    def _update_status(self, ticket_id, new_status):
        """Envoie la mise à jour et rafraîchit le tableau"""
        try:
            ok = self.api.update_ticket(ticket_id, new_status)
            if ok:
                toast(self.page, f"✅ Ticket #{ticket_id} → {new_status}")
                self.refresh_callback()
            else:
                toast(self.page, f"❌ Erreur mise à jour ticket #{ticket_id}")
        except Exception as e:
            toast(self.page, str(e))

    def _open_chat(self, ticket_id):
        # open dialog with chat panel
        chat = ChatPanel(self.page, self.api, ticket_id)
        dlg = ft.AlertDialog(content=chat, actions=[ft.TextButton("Fermer", on_click=lambda e: setattr(dlg, 'open', False))])
        self.page.dialog = dlg
        dlg.open = True
        chat.refresh_messages()
        self.page.update()
