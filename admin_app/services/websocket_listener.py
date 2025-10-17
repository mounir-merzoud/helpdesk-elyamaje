import json, threading, websocket
from ..utils.notifications import toast, notify

def start_admin_websocket(page, ws_url, refresh_callback):
    """Écoute les événements WebSocket et actualise en temps réel"""

    def on_message(ws, msg):
        try:
            data = json.loads(msg)
            event = data.get("event")

            if event == "new_ticket":
                tid = data.get("ticket_id")
                notify("🆕 Nouveau ticket", f"Ticket #{tid} reçu.")
                toast(page, f"🆕 Nouveau ticket #{tid}")
                refresh_callback()

            elif event == "ticket_updated":
                tid = data.get("ticket_id")
                status = data.get("statut")
                notify("🔄 Ticket mis à jour", f"#{tid} → {status}")
                toast(page, f"🔄 Ticket #{tid} → {status}")
                refresh_callback()

            elif event == "new_message":
                msg = data.get("message")
                # notify admin and refresh
                notify("💬 Nouveau message", f"Ticket #{msg.get('ticket_id')}")
                toast(page, f"💬 Nouveau message ticket #{msg.get('ticket_id')}")
                try:
                    refresh_callback()
                except Exception:
                    pass

        except Exception as e:
            toast(page, f"⚠️ Erreur WebSocket : {e}")

    def run():
        ws = websocket.WebSocketApp(ws_url, on_message=on_message)
        ws.run_forever()

    threading.Thread(target=run, daemon=True).start()
