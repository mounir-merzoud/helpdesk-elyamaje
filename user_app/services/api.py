# user_app/services/api.py
import requests

class TicketAPI:
    def __init__(self, base_url: str):
        self.base = base_url.rstrip("/")

    def create_ticket(self, data: dict):
        r = requests.post(f"{self.base}/api/tickets", json=data, timeout=6)
        r.raise_for_status()
        return r.ok

    def get_tickets(self):
        r = requests.get(f"{self.base}/api/tickets", timeout=6)
        r.raise_for_status()
        return r.json().get("tickets", [])

    def get_messages(self, ticket_id):
        r = requests.get(f"{self.base}/api/tickets/{ticket_id}/messages", timeout=6)
        r.raise_for_status()
        return r.json().get("messages", [])

    def post_message(self, ticket_id, sender, email, message):
        r = requests.post(f"{self.base}/api/tickets/{ticket_id}/messages", json={"sender": sender, "email": email, "message": message}, timeout=6)
        r.raise_for_status()
        return r.ok
