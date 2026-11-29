from typing import Callable
import flet as ft

from ui.theme import (
    BORDER_COLOR,
    BTN_BG_COLOR,
    CARD_COLOR,
    DANGER_BG,
    DANGER_BORDER,
    SNACK_BG,
    TEXT_PRIMARY,
)


def make_card(content: ft.Control) -> ft.Container:
    return ft.Container(
        content=content,
        bgcolor=CARD_COLOR,
        border=ft.border.all(1, BORDER_COLOR),
        border_radius=14,
        padding=14,
    )


def make_action_button(
    label: str,
    icon: str,
    on_click: Callable[[ft.ControlEvent], None],
    danger: bool = False,
) -> ft.ElevatedButton:
    return ft.ElevatedButton(
        content=ft.Row(
            controls=[
                ft.Icon(icon, size=18, color=TEXT_PRIMARY),
                ft.Text(label, size=13, color=TEXT_PRIMARY),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=6,
        ),
        bgcolor=DANGER_BG if danger else BTN_BG_COLOR,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
            side=ft.BorderSide(1, DANGER_BORDER if danger else BORDER_COLOR),
            padding=ft.padding.symmetric(vertical=14),
        ),
        expand=True,
        on_click=on_click,
    )


def show_snack(page: ft.Page, message: str, is_error: bool = False) -> None:
    page.snack_bar = ft.SnackBar(
        content=ft.Text(message, color=TEXT_PRIMARY),
        bgcolor=DANGER_BG if is_error else SNACK_BG,
        duration=2000,
    )
    page.snack_bar.open = True
    page.update()
