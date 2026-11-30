import base64
from typing import Optional
import flet as ft

from core.state import AppState
from core.ws_service import WSService
from ui.components import make_action_button, make_card, show_snack
from ui.settings_dialog import build_settings_dialog
from ui.theme import (
    BG_COLOR,
    BORDER_COLOR,
    BTN_BG_COLOR,
    OFFLINE_COLOR,
    ONLINE_COLOR,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


class MainView:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.state = AppState()

        # Элементы статуса
        self.vps_dot = ft.Container(width=10, height=10, border_radius=5, bgcolor=OFFLINE_COLOR)
        self.vps_label = ft.Text("VPS: Офлайн", size=12, color=TEXT_SECONDARY)
        self.pc_dot = ft.Container(width=10, height=10, border_radius=5, bgcolor=OFFLINE_COLOR)
        self.pc_label = ft.Text("ПК: Офлайн", size=12, color=TEXT_SECONDARY, weight=ft.FontWeight.W_600)

        # Элементы статистики
        self.cpu_text = ft.Text("—%", size=22, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY)
        self.ram_text = ft.Text("—%", size=22, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY)
        self.ram_subtext = ft.Text("— / — ГБ", size=11, color=TEXT_SECONDARY)
        self.disk_text = ft.Text("—%", size=22, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY)

        # Громкость
        self.volume_label = ft.Text("Громкость: 50%", size=13, color=TEXT_PRIMARY)
        self.volume_slider = ft.Slider(
            min=0,
            max=100,
            divisions=100,
            value=50,
            active_color=TEXT_PRIMARY,
            inactive_color=BORDER_COLOR,
            on_change_end=self._on_volume_change_end,
        )

        # Скриншот
        self.screenshot_img = ft.Image(
            src="",
            visible=False,
            fit=ft.BoxFit.CONTAIN,
            border_radius=10,
        )
        self.screenshot_status = ft.Text(
            "Нажмите «Скриншот», чтобы получить снимок экрана",
            size=12,
            color=TEXT_SECONDARY,
            text_align=ft.TextAlign.CENTER,
        )

        # Сетка приложений
        self.apps_grid = ft.Row(wrap=True, spacing=8, run_spacing=8)

        # Сервис WebSocket
        self.ws_service = WSService(
            page=page,
            state=self.state,
            on_status_change=self._update_status_ui,
            on_message=self._handle_incoming_message,
            on_error=lambda err: show_snack(self.page, err, is_error=True),
        )

        self.settings_dialog = build_settings_dialog(
            page=page,
            on_saved=self.ws_service.trigger_reconnect,
        )

    def mount(self) -> None:
        self._rebuild_apps_grid()
        self.page.add(
            ft.Column(
                spacing=14,
                controls=[
                    self._build_header(),
                    self._build_stats_card(),
                    self._build_media_card(),
                    self._build_power_card(),
                    self._build_apps_card(),
                    self._build_screenshot_card(),
                ],
            )
        )
        self.page.run_task(self.ws_service.run_loop)

    def _cmd_handler(self, action: str, payload: Optional[dict] = None):
        def _on_click(_: ft.ControlEvent) -> None:
            self.page.run_task(self.ws_service.send_command, action, payload)
        return _on_click

    def _on_volume_change_end(self, e: ft.ControlEvent) -> None:
        level = int(round(e.control.value))
        self.volume_label.value = f"Громкость: {level}%"
        self.page.update()
        self.page.run_task(self.ws_service.send_command, "set_volume", {"level": level})

    def _update_status_ui(self) -> None:
        self.vps_dot.bgcolor = ONLINE_COLOR if self.state.vps_connected else OFFLINE_COLOR
        self.vps_label.value = "VPS: Подключён" if self.state.vps_connected else "VPS: Офлайн"

        self.pc_dot.bgcolor = ONLINE_COLOR if self.state.pc_online else OFFLINE_COLOR
        self.pc_label.value = "ПК: Online" if self.state.pc_online else "ПК: Offline"
        self.page.update()

    def _rebuild_apps_grid(self) -> None:
        self.apps_grid.controls.clear()
        for app_name in self.state.apps:
            self.apps_grid.controls.append(
                ft.Button(
                    content=app_name.capitalize(),
                    bgcolor=BTN_BG_COLOR,
                    color=TEXT_PRIMARY,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=10),
                        side=ft.BorderSide(1, BORDER_COLOR),
                        padding=ft.Padding.symmetric(horizontal=14, vertical=12),
                    ),
                    on_click=self._cmd_handler("launch_app", {"app": app_name}),
                )
            )

    def _handle_incoming_message(self, msg: dict) -> None:
        msg_type = msg.get("type")

        if msg_type == "pc_status":
            self.state.pc_online = bool(msg.get("online", False))
            self._update_status_ui()
            if self.state.pc_online:
                self.page.run_task(self.ws_service.send_command, "get_stats")
            return

        if msg_type != "response":
            return

        action = msg.get("action")
        if msg.get("status") != "ok":
            show_snack(self.page, msg.get("message", "Ошибка выполнения"), is_error=True)
            return

        data = msg.get("data", {})
        if action == "get_stats":
            self.cpu_text.value = f"{data.get('cpu_percent', 0)}%"
            self.ram_text.value = f"{data.get('ram_percent', 0)}%"
            self.ram_subtext.value = f"{data.get('ram_used_gb', 0)} / {data.get('ram_total_gb', 0)} ГБ"
            self.disk_text.value = f"{data.get('disk_percent', 0)}%"

            vol = data.get("volume", 50)
            self.volume_slider.value = vol
            muted_suffix = " (Mute)" if data.get("muted") else ""
            self.volume_label.value = f"Громкость: {vol}%{muted_suffix}"

            if isinstance(data.get("apps"), list):
                self.state.apps = data["apps"]
                self._rebuild_apps_grid()

            self.page.update()

        elif action == "screenshot":
            b64 = data.get("image_base64", "")
            if b64:
                self.screenshot_img.src = base64.b64decode(b64)
                self.screenshot_img.visible = True
                self.screenshot_status.value = f"Обновлено ({data.get('width')}x{data.get('height')})"
                self.page.update()

        elif action == "toggle_mute":
            show_snack(self.page, "Звук выключен" if data.get("muted") else "Звук включён")

        elif action == "launch_app":
            show_snack(self.page, f"Запущено: {data.get('launched')}")

        elif action in ("lock", "sleep", "reboot", "shutdown"):
            show_snack(self.page, f"Команда «{action}» выполнена")

    def _build_header(self) -> ft.Row:
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Column(
                    spacing=4,
                    controls=[
                        ft.Text("PC REMOTE", size=18, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                        ft.Row(
                            spacing=12,
                            controls=[
                                ft.Row([self.vps_dot, self.vps_label], spacing=5),
                                ft.Row([self.pc_dot, self.pc_label], spacing=5),
                            ],
                        ),
                    ],
                ),
                ft.IconButton(
                    icon=ft.Icons.SETTINGS_OUTLINED,
                    icon_color=TEXT_PRIMARY,
                    on_click=lambda _: self.page.show_dialog(self.settings_dialog),
                ),
            ],
        )

    def _build_stats_card(self) -> ft.Container:
        return make_card(
            ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text("СИСТЕМА", size=12, weight=ft.FontWeight.BOLD, color=TEXT_SECONDARY),
                            ft.IconButton(
                                icon=ft.Icons.REFRESH,
                                icon_size=18,
                                icon_color=TEXT_PRIMARY,
                                on_click=self._cmd_handler("get_stats"),
                            ),
                        ],
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_AROUND,
                        controls=[
                            ft.Column([ft.Text("CPU", size=11, color=TEXT_SECONDARY), self.cpu_text], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                            ft.Column([ft.Text("RAM", size=11, color=TEXT_SECONDARY), self.ram_text, self.ram_subtext], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                            ft.Column([ft.Text("ДИСК", size=11, color=TEXT_SECONDARY), self.disk_text], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        ],
                    ),
                ],
            )
        )

    def _build_media_card(self) -> ft.Container:
        return make_card(
            ft.Column(
                spacing=10,
                controls=[
                    ft.Text("МЕДИА И ЗВУК", size=12, weight=ft.FontWeight.BOLD, color=TEXT_SECONDARY),
                    self.volume_label,
                    self.volume_slider,
                    ft.Row(
                        spacing=8,
                        controls=[
                            make_action_button("Пред.", ft.Icons.SKIP_PREVIOUS, self._cmd_handler("media_prev")),
                            make_action_button("Пауза", ft.Icons.PLAY_ARROW, self._cmd_handler("media_play_pause")),
                            make_action_button("След.", ft.Icons.SKIP_NEXT, self._cmd_handler("media_next")),
                            make_action_button("Mute", ft.Icons.VOLUME_OFF, self._cmd_handler("toggle_mute")),
                        ],
                    ),
                ],
            )
        )

    def _build_power_card(self) -> ft.Container:
        return make_card(
            ft.Column(
                spacing=10,
                controls=[
                    ft.Text("ПИТАНИЕ", size=12, weight=ft.FontWeight.BOLD, color=TEXT_SECONDARY),
                    ft.Row(
                        spacing=8,
                        controls=[
                            make_action_button("Блок", ft.Icons.LOCK_OUTLINE, self._cmd_handler("lock")),
                            make_action_button("Сон", ft.Icons.BEDTIME_OUTLINED, self._cmd_handler("sleep")),
                        ],
                    ),
                    ft.Row(
                        spacing=8,
                        controls=[
                            make_action_button("Рестарт", ft.Icons.RESTART_ALT, self._cmd_handler("reboot"), danger=True),
                            make_action_button("Выключить", ft.Icons.POWER_SETTINGS_NEW, self._cmd_handler("shutdown"), danger=True),
                        ],
                    ),
                ],
            )
        )

    def _build_apps_card(self) -> ft.Container:
        return make_card(
            ft.Column(
                spacing=10,
                controls=[
                    ft.Text("БЫСТРЫЙ ЗАПУСК", size=12, weight=ft.FontWeight.BOLD, color=TEXT_SECONDARY),
                    self.apps_grid,
                ],
            )
        )

    def _build_screenshot_card(self) -> ft.Container:
        return make_card(
            ft.Column(
                spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text("ЭКРАН", size=12, weight=ft.FontWeight.BOLD, color=TEXT_SECONDARY),
                            ft.Button(
                                content="Скриншот",
                                icon=ft.Icons.CAMERA_ALT_OUTLINED,
                                bgcolor=TEXT_PRIMARY,
                                color=BG_COLOR,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                                on_click=self._cmd_handler("screenshot"),
                            ),
                        ],
                    ),
                    self.screenshot_img,
                    self.screenshot_status,
                ],
            )
        )
