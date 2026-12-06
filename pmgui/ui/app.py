"""Сборка приложения: страница, шапка с поинтами, вкладки внизу."""
import flet as ft

from . import theme, widgets
from .screens import CreateScreen, PenaltiesScreen, ShopScreen, TasksScreen


class App:
    def __init__(self, page, service):
        self.page = page
        self.service = service

    def start(self):
        page = self.page
        page.title = "Задачи и поинты"
        page.theme = theme.build_theme()
        page.padding = 0
        # размер окна работает только на ПК, на телефоне эти строки ни на что не влияют
        page.window.width = theme.WINDOW_WIDTH
        page.window.height = theme.WINDOW_HEIGHT

        self.points_text = widgets.points_number()
        self.screens = [
            TasksScreen(self.service, self.refresh_all),
            CreateScreen(self.service, self.refresh_all),
            ShopScreen(self.service, self.refresh_all),
            PenaltiesScreen(self.service, self.refresh_all),
        ]
        # все экраны остаются на странице, переключается только видимость
        self.body = ft.Column(
            [s.view for s in self.screens],
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        self._show(0)

        page.navigation_bar = ft.NavigationBar(
            selected_index=0,
            on_change=self._on_nav,
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icons.CHECK_CIRCLE_OUTLINE, label="Задачи"
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.ADD_CIRCLE_OUTLINE, label="Новая"
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.SHOPPING_BAG_OUTLINED, label="Магазин"
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.REMOVE_CIRCLE_OUTLINE, label="Штрафы"
                ),
            ],
        )

        page.add(
            ft.SafeArea(
                expand=True,
                content=ft.Container(
                    expand=True,
                    padding=theme.PAGE_PADDING,
                    content=ft.Column(
                        [widgets.points_header(self.points_text), self.body],
                        spacing=theme.GAP,
                        expand=True,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    ),
                ),
            )
        )
        self.refresh_all()

    def refresh_all(self):
        self.points_text.value = str(self.service.points)
        for screen in self.screens:
            screen.refresh()
        self.page.update()

    def _show(self, index):
        for i, screen in enumerate(self.screens):
            screen.view.visible = i == index

    def _on_nav(self, e):
        for screen in self.screens:
            screen.clear_messages()
        self._show(e.control.selected_index)
        self.refresh_all()
