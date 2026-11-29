from typing import Callable
import flet as ft

from core.storage import load_credentials, save_credentials
from ui.components import show_snack
from ui.theme import BG_COLOR, BORDER_COLOR, CARD_COLOR, TEXT_PRIMARY


def build_settings_dialog(
    page: ft.Page,
    on_saved: Callable[[], None],
) -> ft.AlertDialog:
    saved_url, saved_token = load_credentials(page)

    vps_url_field = ft.TextField(
        label="Адрес VPS (wss://.../ws/client)",
        value=saved_url,
        border_color=BORDER_COLOR,
        focused_border_color=TEXT_PRIMARY,
        text_size=13,
    )
    token_field = ft.TextField(
        label="Секретный токен",
        value=saved_token,
        password=True,
        can_reveal_password=True,
        border_color=BORDER_COLOR,
        focused_border_color=TEXT_PRIMARY,
        text_size=13,
    )

    dialog: ft.AlertDialog

    def handle_save(_: ft.ControlEvent) -> None:
        save_credentials(page, vps_url_field.value, token_field.value)
        page.close(dialog)
        show_snack(page, "Настройки сохранены. Переподключение...")
        on_saved()

    dialog = ft.AlertDialog(
        modal=True,
        bgcolor=CARD_COLOR,
        title=ft.Text("Настройки VPS", color=TEXT_PRIMARY, size=18),
        content=ft.Column(
            controls=[vps_url_field, token_field],
            tight=True,
            spacing=12,
        ),
        actions=[
            ft.TextButton("Отмена", on_click=lambda _: page.close(dialog)),
            ft.ElevatedButton(
                "Сохранить",
                bgcolor=TEXT_PRIMARY,
                color=BG_COLOR,
                on_click=handle_save,
            ),
        ],
    )
    return dialog
