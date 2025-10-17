import requests

class TicketAPI:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")

    def get_tickets(self):
        try:
            res = requests.get(f"{self.base_url}/api/tickets", timeout=6)
            res.raise_for_status()
            return res.json().get("tickets", [])
        except Exception as e:
            raise RuntimeError(f"Erreur API get_tickets : {e}")

    def update_ticket(self, ticket_id, new_status):
        try:
            res = requests.post(
                f"{self.base_url}/api/tickets/{ticket_id}/update",
                json={"statut": new_status},
                timeout=6
            )
            return res.ok
        except Exception as e:
            raise RuntimeError(f"Erreur MAJ ticket #{ticket_id} : {e}")

    # --- messages/chat ---
    def get_messages(self, ticket_id):
        try:
            res = requests.get(f"{self.base_url}/api/tickets/{ticket_id}/messages", timeout=6)
            res.raise_for_status()
            return res.json().get("messages", [])
        except Exception as e:
            raise RuntimeError(f"Erreur API get_messages #{ticket_id} : {e}")

    def post_message(self, ticket_id, sender, email, message):
        try:
            res = requests.post(
                f"{self.base_url}/api/tickets/{ticket_id}/messages",
                json={"sender": sender, "email": email, "message": message},
                timeout=6,
            )
            res.raise_for_status()
            return res.ok
        except Exception as e:
            raise RuntimeError(f"Erreur API post_message #{ticket_id} : {e}")
