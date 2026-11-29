import flet as ft

from ui.main_view import MainView
from ui.theme import BG_COLOR


def main(page: ft.Page) -> None:
    page.title = "PC Remote"
    page.bgcolor = BG_COLOR
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = ft.padding.only(left=16, right=16, top=12, bottom=24)
    page.scroll = ft.ScrollMode.AUTO

    view = MainView(page)
    view.mount()


if __name__ == "__main__":
    ft.app(target=main)
