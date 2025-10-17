# user_app/components/profile_card.py
import flet as ft, json, os

# store user_info.json next to the package (user_app/user_info.json)
USER_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "user_info.json"))

def load_user():
    if os.path.exists(USER_FILE):
        try:
            with open(USER_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_user(info: dict):
    with open(USER_FILE, "w", encoding="utf-8") as f:
        json.dump(info, f)

def build_profile_fields(SITES):
    user = load_user()
    name  = ft.TextField(label="Nom complet *", value=user.get("nom", ""), autofocus=True)
    email = ft.TextField(label="Email *", value=user.get("email", ""))
    site  = ft.Dropdown(label="Site *", options=[ft.dropdown.Option(s) for s in SITES], value=user.get("site"))
    return name, email, site
