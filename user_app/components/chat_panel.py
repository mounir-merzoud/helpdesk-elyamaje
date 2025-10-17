import flet as ft

class ChatPanel(ft.UserControl):
    def __init__(self, page, api, ticket_id, user_email):
        super().__init__()
        self.page = page
        self.api = api
        self.ticket_id = ticket_id
        self.user_email = user_email
        self.messages_col = ft.Column()
        self.input = ft.TextField(expand=True, multiline=True, min_lines=1, max_lines=4)

    def build(self):
        return ft.Column([
            ft.Text(f"Conversation ticket #{self.ticket_id}", weight=ft.FontWeight.BOLD),
            ft.Container(content=self.messages_col, expand=True, padding=10, border=ft.border.all(1, ft.colors.GREY)) ,
            ft.Row([
                self.input,
                ft.ElevatedButton("Envoyer", on_click=self._send)
            ])
        ], expand=True)

    def refresh_messages(self):
        try:
            msgs = self.api.get_messages(self.ticket_id)
            self.messages_col.controls.clear()
            for m in msgs:
                sender = m.get('sender')
                text = m.get('message')
                ts = m.get('date_created') or ''
                self.messages_col.controls.append(ft.Text(f"[{sender}] {text}  {ts}"))
            self.update()
        except Exception as e:
            from ..utils.ui import toast
            toast(self.page, str(e))

    def _send(self, e=None):
        text = self.input.value.strip()
        if not text:
            return
        try:
            ok = self.api.post_message(self.ticket_id, 'user', self.user_email, text)
            if ok:
                self.input.value = ''
                self.refresh_messages()
        except Exception as ex:
            from ..utils.ui import toast
            toast(self.page, str(ex))
