from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import sqlite3, json

app = FastAPI()
DB_PATH = "support.db"

admin_clients = []
user_clients = {}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titre TEXT NOT NULL,
        description TEXT,
        statut TEXT NOT NULL,
        nom TEXT,
        email TEXT,
        site TEXT,
        urgence TEXT,
        date_creation TEXT,
        date_maj TEXT
    )
    """)
    conn.commit()
    c.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticket_id INTEGER NOT NULL,
        sender TEXT NOT NULL,
        email TEXT,
        message TEXT NOT NULL,
        date_created TEXT
    )
    """)
    conn.commit()

    conn.close()

@app.get("/api/tickets")
async def get_tickets():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM tickets ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()

    tickets = [
        {
            "id": r[0],
            "titre": r[1],
            "description": r[2],
            "statut": r[3],
            "nom": r[4],
            "email": r[5],
            "site": r[6],
            "urgence": r[7],
            "date_creation": r[8],
            "date_maj": r[9],
        }
        for r in rows
    ]
    return {"tickets": tickets}


@app.post("/api/tickets")
async def create_ticket(data: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO tickets (titre, description, statut, nom, email, site, urgence, date_creation, date_maj)
        VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
    """, (
        data.get("titre"),
        data.get("description", ""),
        data.get("statut", "À traiter"),
        data.get("nom"),
        data.get("email"),
        data.get("site"),
        data.get("urgence", "Moyenne"),
    ))
    conn.commit()
    ticket_id = c.lastrowid
    conn.close()

    # Notification broadcast
    await broadcast({"event": "new_ticket", "ticket_id": ticket_id})
    return {"status": "ok", "ticket_id": ticket_id}


@app.post("/api/tickets/{ticket_id}/update")
async def update_ticket(ticket_id: int, data: dict):
    new_status = data.get("statut", "En cours")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE tickets SET statut=?, date_maj=datetime('now') WHERE id=?", (new_status, ticket_id))
    conn.commit()
    conn.close()

    await broadcast({"event": "ticket_updated", "ticket_id": ticket_id, "statut": new_status})
    return {"status": "ok"}


async def broadcast(message: dict):
    msg_json = json.dumps(message)
    for ws in list(admin_clients):
        try:
            await ws.send_text(msg_json)
        except:
            admin_clients.remove(ws)
    for ws in list(user_clients.values()):
        try:
            await ws.send_text(msg_json)
        except:
            pass


async def broadcast_message(message: dict, to_email: str | None = None):
    """Broadcast a chat message to admin clients and optionally to a specific user by email."""
    msg_json = json.dumps({"event": "new_message", "message": message})
    # send to admins
    for ws in list(admin_clients):
        try:
            await ws.send_text(msg_json)
        except:
            admin_clients.remove(ws)

    # send to a specific user if online, else broadcast to all users
    if to_email:
        ws = user_clients.get(to_email)
        if ws:
            try:
                await ws.send_text(msg_json)
            except:
                user_clients.pop(to_email, None)
        return

    for ws in list(user_clients.values()):
        try:
            await ws.send_text(msg_json)
        except:
            pass


@app.get("/api/tickets/{ticket_id}/messages")
async def get_messages(ticket_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, ticket_id, sender, email, message, date_created FROM messages WHERE ticket_id=? ORDER BY id ASC", (ticket_id,))
    rows = c.fetchall()
    conn.close()

    msgs = [
        {
            "id": r[0],
            "ticket_id": r[1],
            "sender": r[2],
            "email": r[3],
            "message": r[4],
            "date_created": r[5],
        }
        for r in rows
    ]
    return {"messages": msgs}


@app.post("/api/tickets/{ticket_id}/messages")
async def post_message(ticket_id: int, data: dict):
    sender = data.get("sender") or "user"
    email = data.get("email")
    message_text = data.get("message", "")

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO messages (ticket_id, sender, email, message, date_created) VALUES (?, ?, ?, ?, datetime('now'))",
        (ticket_id, sender, email, message_text)
    )
    conn.commit()
    msg_id = c.lastrowid
    conn.close()

    message = {
        "id": msg_id,
        "ticket_id": ticket_id,
        "sender": sender,
        "email": email,
        "message": message_text,
        "date_created": None,
    }

    # broadcast to admin and to the user who sent it (if email provided)
    await broadcast_message(message, to_email=email if email else None)

    return {"status": "ok", "message_id": msg_id}


@app.websocket("/ws_admin")
async def websocket_admin(ws: WebSocket):
    await ws.accept()
    admin_clients.append(ws)
    print("✅ Admin connecté :", ws.client)
    try:
        while True:
            await ws.receive_text()
    except:
        admin_clients.remove(ws)
        print("❌ Admin déconnecté :", ws.client)


@app.websocket("/ws_user/{email}")
async def websocket_user(ws: WebSocket, email: str):
    await ws.accept()
    user_clients[email] = ws
    print(f"👤 User connecté : {email}")
    try:
        while True:
            await ws.receive_text()
    except:
        user_clients.pop(email, None)
        print(f"❌ User déconnecté : {email}")


if __name__ == "__main__":
    import uvicorn
    init_db()
    print("🚀 Serveur Support Elyamaje (historique & synchro) lancé sur http://0.0.0.0:8000")
    uvicorn.run(app, host="0.0.0.0", port=8001)
