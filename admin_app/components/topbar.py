import flet as ft

def TopBar(title_text, refresh_callback, statut_filter, search_field):
    """Composant TopBar (titre + filtres + recherche)"""
    return ft.Row(
        [
            ft.Text(title_text, size=22, weight=ft.FontWeight.BOLD),
            ft.Container(expand=True),
            statut_filter,
            search_field,
            ft.IconButton(icon=ft.icons.REFRESH, tooltip="Rafraîchir", on_click=refresh_callback),
        ],
        alignment=ft.MainAxisAlignment.START,
    )
