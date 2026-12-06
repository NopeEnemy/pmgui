"""Все цвета, размеры и отступы в одном месте.

Меняешь здесь - меняется везде. Для Android ничего переписывать не нужно:
размеры мягкие, шрифт берётся системный (на телефоне подставится свой).
"""
import flet as ft

# цвета
SEED_COLOR = ft.Colors.TEAL  # из него Flet строит всю палитру
HEADER_BG = ft.Colors.PRIMARY_CONTAINER
CARD_BG = ft.Colors.SECONDARY_CONTAINER
MUTED = ft.Colors.OUTLINE
ERROR = ft.Colors.ERROR
SUCCESS = ft.Colors.PRIMARY

# отступы и скругления
PAGE_PADDING = 16
GAP = 10
CARD_PADDING = 12
CARD_RADIUS = 14
HEADER_RADIUS = 20
HEADER_PADDING = 12  # высота окна с поинтами

# размеры текста
TEXT_BIG = 32
TEXT_TITLE = 20
TEXT_BODY = 16
TEXT_SMALL = 13

# окно на ПК в формате телефона (на Android не используется)
WINDOW_WIDTH = 400
WINDOW_HEIGHT = 760


def build_theme():
    return ft.Theme(color_scheme_seed=SEED_COLOR)
