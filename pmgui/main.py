import os
import sys

# Папка этого файла должна быть первой в путях поиска модулей, иначе Python может
# не найти service и ui (так бывает при запуске из другой папки или в особых
# режимах запуска PyCharm) или подхватить чужие модули с такими же именами.
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import flet as ft  # noqa: E402

from service import Service  # noqa: E402
from ui.app import App  # noqa: E402


def main(page: ft.Page):
    App(page, Service()).start()


if __name__ == "__main__":
    ft.run(main)
