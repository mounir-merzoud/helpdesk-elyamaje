# user_app/components/ticket_form.py
import flet as ft
from ..utils.ui import toast
from ..components.profile_card import save_user

def TicketForm(page, api, name, email, site, urgences, refresh_tickets):
    titre = ft.TextField(label="Titre *")
    desc  = ft.TextField(label="Description", multiline=True, min_lines=4)
    urgence = ft.Dropdown(label="Urgence", options=[ft.dropdown.Option(u) for u in urgences], value="Moyenne")

    def submit(e):
        if not name.value.strip() or not email.value.strip() or not site.value:
            toast(page, "⚠️ Merci de renseigner Nom, Email et Site.")
            return
        if not titre.value.strip():
            toast(page, "❗ Le titre est obligatoire.")
            return

        save_user({"nom": name.value, "email": email.value, "site": site.value})

        payload = {
            "nom": name.value.strip(),
            "email": email.value.strip(),
            "site": site.value,
            "titre": titre.value.strip(),
            "description": desc.value.strip(),
            "urgence": urgence.value,
            "statut": "À traiter",
        }
        try:
            ok = api.create_ticket(payload)
            if ok:
                toast(page, "✅ Ticket envoyé au support.")
                titre.value = ""
                desc.value = ""
                page.update()
                refresh_tickets()
        except Exception as ex:
            # show full error to help debugging (short)
            toast(page, f"⚠️ Erreur envoi ticket: {ex}")

    return ft.Column([
        ft.Text("Nouveau ticket", weight=ft.FontWeight.BOLD),
        titre, desc, urgence,
        ft.ElevatedButton("Envoyer", icon=ft.icons.SEND, on_click=submit)
    ], tight=True, spacing=10)
