"""Три экрана. Они собирают элементы из widgets и вызывают методы Service.

У каждого экрана есть:
  view             - то, что показывается на экране
  refresh()        - перечитать данные и перерисовать список
  clear_messages() - убрать сообщения при смене вкладки
on_changed - функция из app.py: обновляет поинты, все экраны и страницу.
"""
import flet as ft

from service import DEFAULT_NOTEBOOK

from . import widgets

ALL = "Все"  # пункт «все блокноты» в фильтре


class TasksScreen:
    def __init__(self, service, on_changed):
        self.service = service
        self.on_changed = on_changed
        self.message = widgets.message_text()
        self.selected = ALL
        self.filter_row = ft.Row(scroll=ft.ScrollMode.AUTO)
        self.list = ft.ListView(spacing=10, expand=True)
        self.view = widgets.screen_column(
            [widgets.screen_title("Задачи"), self.filter_row, self.message, self.list]
        )

    def refresh(self):
        # невыполненные сверху, выполненные внизу
        notebooks = self.service.notebooks()
        if self.selected != ALL and self.selected not in notebooks:
            self.selected = ALL
        self.filter_row.controls = widgets.chips(
            [ALL] + notebooks, self.selected, self._pick
        )
        tasks = [t for t in self.service.tasks() if self.selected in (ALL, t.notebook)]
        tasks.sort(key=lambda t: t.done)  # невыполненные сверху
        if tasks:
            self.list.controls = [
                widgets.task_card(t, self._complete, self._remove) for t in tasks
            ]
        else:
            self.list.controls = [
                widgets.hint_text("Задач пока нет. Создай первую на вкладке «Новая».")
            ]

    def clear_messages(self):
        self.message.value = ""

    def _pick(self, e):
        self.selected = e.control.data
        self.on_changed()

    def _complete(self, e):
        widgets.show_message(self.message, self.service.complete_task(e.control.data))
        self.on_changed()

    def _remove(self, e):
        widgets.show_message(self.message, self.service.remove_task(e.control.data))
        self.on_changed()


class CreateScreen:
    def __init__(self, service, on_changed):
        self.service = service
        self.on_changed = on_changed

        self.task_name = widgets.text_input("Название задачи", on_submit=self._add_task)
        self.task_reward = widgets.text_input(
            "Награда в поинтах", number=True, value="5", on_submit=self._add_task
        )
        self.task_message = widgets.message_text()
        self.task_notebook = DEFAULT_NOTEBOOK
        self.notebook_row = ft.Row(scroll=ft.ScrollMode.AUTO)
        self.notebook_name = widgets.text_input(
            "Название блокнота", on_submit=self._add_notebook
        )
        self.notebook_message = widgets.message_text()

        self.item_name = widgets.text_input("Название награды", on_submit=self._add_item)
        self.item_price = widgets.text_input(
            "Цена в поинтах", number=True, value="20", on_submit=self._add_item
        )
        self.item_message = widgets.message_text()

        self.penalty_name = widgets.text_input("Название штрафа", on_submit=self._add_penalty)
        self.penalty_amount = widgets.text_input(
            "Штраф в поинтах", number=True, value="5", on_submit=self._add_penalty
        )
        self.penalty_message = widgets.message_text()

        self.view = widgets.screen_column(
            [
                widgets.screen_title("Новая задача"),
                self.task_name,
                self.task_reward,
                widgets.hint_text("Блокнот"),
                self.notebook_row,
                widgets.primary_button("Добавить задачу", self._add_task),
                self.task_message,
                ft.Divider(),
                widgets.screen_title("Новый блокнот"),
                self.notebook_name,
                widgets.primary_button("Добавить блокнот", self._add_notebook),
                self.notebook_message,
                ft.Divider(),
                widgets.screen_title("Новая награда в магазин"),
                self.item_name,
                self.item_price,
                widgets.primary_button("Добавить награду", self._add_item),
                self.item_message,
                ft.Divider(),
                widgets.screen_title("Новый штраф"),
                self.penalty_name,
                self.penalty_amount,
                widgets.primary_button("Добавить штраф", self._add_penalty),
                self.penalty_message,
            ]
        )

    def refresh(self):
        notebooks = self.service.notebooks()
        if self.task_notebook not in notebooks:
            self.task_notebook = DEFAULT_NOTEBOOK
        self.notebook_row.controls = widgets.chips(
            notebooks, self.task_notebook, self._pick_notebook
        )

    def clear_messages(self):
        self.task_message.value = ""
        self.notebook_message.value = ""
        self.item_message.value = ""
        self.penalty_message.value = ""

    def _add_task(self, e):
        result = self.service.add_task(
            self.task_name.value, self.task_reward.value, self.task_notebook
        )
        self._apply(result, self.task_name, self.task_reward, self.task_message)

    def _pick_notebook(self, e):
        self.task_notebook = e.control.data
        self.on_changed()

    def _add_notebook(self, e):
        name = (self.notebook_name.value or "").strip()
        result = self.service.add_notebook(name)
        if result.ok:
            self.task_notebook = name  # новый блокнот сразу выбран для новых задач
        self._apply(result, self.notebook_name, None, self.notebook_message)

    def _add_item(self, e):
        result = self.service.add_item(self.item_name.value, self.item_price.value)
        self._apply(result, self.item_name, self.item_price, self.item_message)

    def _add_penalty(self, e):
        result = self.service.add_penalty(self.penalty_name.value, self.penalty_amount.value)
        self._apply(result, self.penalty_name, self.penalty_amount, self.penalty_message)

    def _apply(self, result, name_field, number_field, message):
        name_field.error_text = None
        if number_field is not None:
            number_field.error_text = None
        if result.ok:
            name_field.value = ""
            name_field.update()  # явно очищаем поле на экране
        elif result.field == "name":
            name_field.error_text = result.message
        elif result.field == "number" and number_field is not None:
            number_field.error_text = result.message
        widgets.show_message(message, result)
        self.on_changed()


class ShopScreen:
    def __init__(self, service, on_changed):
        self.service = service
        self.on_changed = on_changed
        self.message = widgets.message_text()
        self.list = ft.ListView(spacing=10, expand=True)
        self.view = widgets.screen_column(
            [widgets.screen_title("Магазин"), self.message, self.list]
        )

    def refresh(self):
        items = self.service.items()
        if items:
            self.list.controls = [
                widgets.item_card(i, self._buy, self._remove) for i in items
            ]
        else:
            self.list.controls = [
                widgets.hint_text("В магазине пока пусто. Добавь награду на вкладке «Новая».")
            ]

    def clear_messages(self):
        self.message.value = ""

    def _buy(self, e):
        widgets.show_message(self.message, self.service.buy_item(e.control.data))
        self.on_changed()

    def _remove(self, e):
        widgets.show_message(self.message, self.service.remove_item(e.control.data))
        self.on_changed()


class PenaltiesScreen:
    def __init__(self, service, on_changed):
        self.service = service
        self.on_changed = on_changed
        self.message = widgets.message_text()
        self.list = ft.ListView(spacing=10, expand=True)
        self.view = widgets.screen_column(
            [widgets.screen_title("Штрафы"), self.message, self.list]
        )

    def refresh(self):
        penalties = self.service.penalties()
        if penalties:
            self.list.controls = [
                widgets.penalty_card(p, self._apply, self._remove) for p in penalties
            ]
        else:
            self.list.controls = [
                widgets.hint_text("Штрафов пока нет. Добавь штраф на вкладке «Новая».")
            ]

    def clear_messages(self):
        self.message.value = ""

    def _apply(self, e):
        widgets.show_message(self.message, self.service.apply_penalty(e.control.data))
        self.on_changed()

    def _remove(self, e):
        widgets.show_message(self.message, self.service.remove_penalty(e.control.data))
        self.on_changed()
