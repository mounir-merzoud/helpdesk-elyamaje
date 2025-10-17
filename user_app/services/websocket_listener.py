# user_app/services/websocket_listener.py
import websocket, threading

def start_user_websocket(email, base_ws_url, on_message):
    """Lance un thread WebSocket pour écouter les mises à jour de tickets"""
    def ws_thread():
        ws_url = f"{base_ws_url}/{email}"
        def _on_message(ws, msg):
            try:
                on_message(msg)
            except Exception:
                try:
                    on_message(None)
                except:
                    pass

        ws = websocket.WebSocketApp(
            ws_url,
            on_message=_on_message,
            on_error=lambda ws, err: None,
            on_close=lambda ws, code, msg: None,
        )
        ws.run_forever()

    threading.Thread(target=ws_thread, daemon=True).start()
