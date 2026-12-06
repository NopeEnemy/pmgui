"""Мелкие переиспользуемые элементы. Тут только внешний вид, никакой логики."""
import flet as ft

from . import theme


def points_number():
    return ft.Text("0", size=theme.TEXT_BIG, weight=ft.FontWeight.BOLD)


def points_header(points_text):
    return ft.Container(
        bgcolor=theme.HEADER_BG,
        border_radius=theme.HEADER_RADIUS,
        padding=theme.HEADER_PADDING,
        content=ft.Column(
            [ft.Text("Твои поинты", size=theme.TEXT_SMALL), points_text],
            spacing=0,
        ),
    )


def screen_column(controls):
    """Вертикальная колонка экрана: на всю ширину, с прокруткой."""
    return ft.Column(
        controls,
        spacing=theme.GAP,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )


def screen_title(text):
    return ft.Text(text, size=theme.TEXT_TITLE, weight=ft.FontWeight.BOLD)


def hint_text(text):
    return ft.Text(text, size=theme.TEXT_SMALL, color=theme.MUTED)


def message_text():
    return ft.Text("", size=theme.TEXT_SMALL)


def show_message(control, result):
    """Показывает итог действия. Ошибки полей формы выводятся у самого поля."""
    control.value = "" if result.field else result.message
    control.color = theme.SUCCESS if result.ok else theme.ERROR


def text_input(label, *, number=False, value="", on_submit=None):
    return ft.TextField(
        label=label,
        value=value,
        text_size=theme.TEXT_BODY,
        keyboard_type=ft.KeyboardType.NUMBER if number else ft.KeyboardType.TEXT,
        on_submit=on_submit,
        # пустой обработчик заставляет Flet передавать набранный текст в Python сразу
        on_change=lambda e: None,
    )


def primary_button(text, on_click):
    return ft.Button(text, on_click=on_click)


def card(content):
    return ft.Container(
        bgcolor=theme.CARD_BG,
        border_radius=theme.CARD_RADIUS,
        padding=theme.CARD_PADDING,
        content=content,
    )


def task_card(task, on_complete, on_remove):
    done = task.done
    return card(
        ft.Row(
            [
                # после выполнения галочка блокируется: снять её нельзя
                ft.Checkbox(
                    value=done, disabled=done, data=task.id, on_change=on_complete
                ),
                ft.Column(
                    [
                        ft.Text(
                            task.name,
                            size=theme.TEXT_BODY,
                            color=theme.MUTED if done else None,
                        ),
                        ft.Text(task.notebook, size=theme.TEXT_SMALL, color=theme.MUTED),
                    ],
                    spacing=0,
                    expand=True,
                ),
                ft.Text(
                    f"+{task.reward}", size=theme.TEXT_BODY, weight=ft.FontWeight.BOLD
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    data=task.id,
                    on_click=on_remove,
                    tooltip="Удалить",
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )


def item_card(item, on_buy, on_remove):
    return card(
        ft.Row(
            [
                ft.Column(
                    [
                        ft.Text(item.name, size=theme.TEXT_BODY),
                        ft.Text(
                            f"{item.price} поинтов",
                            size=theme.TEXT_SMALL,
                            color=None if item.affordable else theme.MUTED,
                        ),
                    ],
                    spacing=0,
                    expand=True,
                ),
                ft.Button("Купить", data=item.id, on_click=on_buy),
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    data=item.id,
                    on_click=on_remove,
                    tooltip="Удалить",
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )


def penalty_card(penalty, on_apply, on_remove):
    return card(
        ft.Row(
            [
                ft.Column(
                    [
                        ft.Text(penalty.name, size=theme.TEXT_BODY),
                        ft.Text(
                            f"-{penalty.amount} поинтов",
                            size=theme.TEXT_SMALL,
                            color=theme.ERROR,
                        ),
                    ],
                    spacing=0,
                    expand=True,
                ),
                ft.Button("Применить", data=penalty.id, on_click=on_apply),
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    data=penalty.id,
                    on_click=on_remove,
                    tooltip="Удалить",
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )


def chips(options, selected, on_pick):
    """Ряд кнопок-выбора: выбранная залита цветом, остальные плоские."""
    return [
        (ft.Button if option == selected else ft.TextButton)(
            option, data=option, on_click=on_pick
        )
        for option in options
    ]
