import flet as ft
from models import STATUSES, URGENCES, SITES

class TicketFormDialog:
    def __init__(self, page, on_submit, initial=None):
        self.page = page
        self.on_submit = on_submit
        self.initial = initial or {}
        self.is_edit = bool(initial)

    def open(self):
        title = ft.TextField(label="Titre*", value=self.initial.get("titre",""), autofocus=True)
        desc = ft.TextField(label="Description", value=self.initial.get("description",""),
                            multiline=True, min_lines=3, max_lines=6)
        statut = ft.Dropdown(label="Statut", options=[ft.dropdown.Option(s) for s in STATUSES],
                             value=self.initial.get("statut", STATUSES[0]))
        assigne = ft.TextField(label="Assigné à", value=self.initial.get("assigne_a",""))
        site = ft.Dropdown(label="Site", options=[ft.dropdown.Option(s) for s in SITES],
                           value=self.initial.get("site", SITES[0]))
        urgence = ft.Dropdown(label="Urgence", options=[ft.dropdown.Option(u) for u in URGENCES],
                              value=self.initial.get("urgence", "Moyenne"))

        def submit(e):
            if not title.value.strip():
                self.page.snack_bar = ft.SnackBar(ft.Text("Le titre est obligatoire."), open=True)
                self.page.update()
                return
            payload = {
                "titre": title.value.strip(),
                "description": desc.value.strip(),
                "statut": statut.value,
                "assigne_a": assigne.value.strip(),
                "site": site.value,
                "urgence": urgence.value,
            }
            self.on_submit(payload)
            dlg.open = False
            self.page.update()

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Modifier le ticket" if self.is_edit else "Nouveau ticket"),
            content=ft.Column([title, desc, statut, assigne, site, urgence], tight=True),
            actions=[
                ft.TextButton("Annuler", on_click=lambda e: setattr(dlg, "open", False)),
                ft.ElevatedButton("Enregistrer", on_click=submit),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.page.dialog = dlg
        dlg.open = True
        self.page.update()
