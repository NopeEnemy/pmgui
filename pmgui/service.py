"""Логика приложения без интерфейса.

Это единственный файл, который знает про Rust-ядро (pmguilib).
Интерфейс (папка ui) работает только с классом Service, поэтому:
  - если друг поменяет API ядра, править нужно только здесь;
  - правила (одноразовая галочка, проверки ввода) лежат в одном месте.

Ядро (колесо 0.3.0) находит задачи, награды и штрафы по номеру в списке (id).
После удаления номера сдвигаются, поэтому интерфейс после каждого действия
заново читает все списки.
"""
from dataclasses import dataclass

import pmguilib

MAX_NAME_LENGTH = 60
MAX_NUMBER = 1000
DEFAULT_NOTEBOOK = "Общее"
DEBUG = True  # печатает в консоль PyCharm, что делает приложение; после отладки поставь False


def _log(*args):
    if DEBUG:
        print("[pmgui]", *args, flush=True)


@dataclass(frozen=True)
class Result:
    """Итог действия. field подсказывает интерфейсу, какое поле формы подсветить."""

    ok: bool
    message: str = ""
    field: str = ""  # "name", "number" или пусто


@dataclass(frozen=True)
class TaskInfo:
    id: int
    name: str
    reward: int
    done: bool
    notebook: str = DEFAULT_NOTEBOOK


@dataclass(frozen=True)
class ItemInfo:
    id: int
    name: str
    price: int
    affordable: bool


@dataclass(frozen=True)
class PenaltyInfo:
    id: int
    name: str
    amount: int


def _parse_number(text):
    """Целое число от 1 до MAX_NUMBER или None."""
    try:
        value = int((text or "").strip())
    except ValueError:
        return None
    return value if 1 <= value <= MAX_NUMBER else None


def _check_name(name):
    """Вернёт Result с ошибкой или None, если название подходит."""
    if not name:
        return Result(False, "Введи название", "name")
    if len(name) > MAX_NAME_LENGTH:
        return Result(False, f"Не длиннее {MAX_NAME_LENGTH} символов", "name")
    return None


def _number_error():
    return Result(False, f"Целое число от 1 до {MAX_NUMBER}", "number")


def _amount(entry):
    """Штрафы в ядре хранятся так же, как награды: сумма лежит в price (или points)."""
    return getattr(entry, "price", getattr(entry, "points", 0))


class Service:
    def __init__(self):
        self._core = pmguilib.UserData.new()
        # Блокноты пока живут здесь: ядро о них не знает. _task_notebook идёт
        # параллельно списку задач ядра (по номеру), поэтому меняем его только тут.
        self._notebooks = [DEFAULT_NOTEBOOK]
        self._task_notebook = []
        self._check_core_version()

    def _check_core_version(self):
        """Понятная ошибка вместо загадочного TypeError, если колесо не подходит."""
        hint = (
            " Попроси друга собрать колесо из актуального lib.rs и поставь его: "
            "pip install --force-reinstall путь\\к\\новому.whl"
        )
        if not (hasattr(self._core, "shop") and hasattr(self._core, "penalties")):
            raise RuntimeError(
                "Установлено старое колесо pmguilib: в нём нет магазина или штрафов."
                + hint
            )
        signature = getattr(pmguilib.UserData.change_task, "__text_signature__", "")
        if signature and "task_id" not in signature:
            raise RuntimeError(
                "Колесо pmguilib не подходит: приложение работает с номерами "
                "задач (task_id), а в этом колесе другой интерфейс." + hint
            )

    @property
    def points(self):
        return self._core.points

    # ---------- задачи ----------
    def tasks(self):
        return [
            TaskInfo(i, t.name, t.reward, t.state, self._notebook_of(i))
            for i, t in enumerate(self._core.list_tasks())
        ]

    def _task(self, task_id):
        return next((t for t in self.tasks() if t.id == task_id), None)

    def _notebook_of(self, task_id):
        if task_id < len(self._task_notebook):
            return self._task_notebook[task_id]
        return DEFAULT_NOTEBOOK

    def notebooks(self):
        return list(self._notebooks)

    def add_notebook(self, name):
        name = (name or "").strip()
        problem = _check_name(name)
        if problem:
            return problem
        if name.casefold() in {n.casefold() for n in self._notebooks}:
            return Result(False, "Такой блокнот уже есть", "name")
        self._notebooks.append(name)
        return Result(True, f"Блокнот добавлен: {name}")

    def add_task(self, name, reward_text, notebook=DEFAULT_NOTEBOOK):
        _log("add_task вызван:", repr(name), repr(reward_text))
        name = (name or "").strip()
        problem = _check_name(name)
        if problem:
            return problem
        reward = _parse_number(reward_text)
        if reward is None:
            return _number_error()
        self._core.add_task(name, reward)
        self._task_notebook.append(notebook if notebook in self._notebooks else DEFAULT_NOTEBOOK)
        _log("задач в ядре:", len(self._core.list_tasks()))
        return Result(True, f"Задача добавлена: {name}")

    def complete_task(self, task_id):
        task = self._task(task_id)
        if task is None:
            return Result(False, "Задача не найдена")
        if task.done:
            return Result(False, "Эта задача уже выполнена")
        # change_task в ядре переключает состояние туда-обратно и поинты за снятие
        # не забирает. Поэтому зовём его только для невыполненной задачи:
        # так галочка одноразовая и поинты нельзя накрутить.
        if not self._core.change_task(task_id):
            return Result(False, "Задача не найдена")
        return Result(True, f"Готово! +{task.reward} поинтов")

    def remove_task(self, task_id):
        task = self._task(task_id)
        if task is None:
            return Result(False, "Задача не найдена")
        self._core.remove_task(task_id)
        if task_id < len(self._task_notebook):
            del self._task_notebook[task_id]
        return Result(True, "Задача удалена")

    # ---------- магазин ----------
    def items(self):
        points = self.points
        return [
            ItemInfo(i, it.name, _amount(it), _amount(it) <= points)
            for i, it in enumerate(self._core.shop)
        ]

    def add_item(self, name, price_text):
        name = (name or "").strip()
        problem = _check_name(name)
        if problem:
            return problem
        price = _parse_number(price_text)
        if price is None:
            return _number_error()
        self._core.add_item(name, price)
        return Result(True, f"Награда добавлена: {name}")

    def remove_item(self, item_id):
        if not self._core.remove_item(item_id):
            return Result(False, "Награда не найдена")
        return Result(True, "Награда удалена")

    def buy_item(self, item_id):
        item = next((i for i in self.items() if i.id == item_id), None)
        if item is None:
            return Result(False, "Награда не найдена")
        if item.price > self.points:
            return Result(
                False, f"Не хватает поинтов: нужно {item.price}, есть {self.points}"
            )
        if not self._core.buy_item(item_id):
            return Result(False, "Не удалось купить")
        return Result(True, f"Куплено: {item.name}")

    # ---------- штрафы ----------
    def penalties(self):
        return [
            PenaltyInfo(i, p.name, _amount(p))
            for i, p in enumerate(self._core.penalties)
        ]

    def add_penalty(self, name, amount_text):
        _log("add_penalty вызван:", repr(name), repr(amount_text))
        name = (name or "").strip()
        problem = _check_name(name)
        if problem:
            return problem
        amount = _parse_number(amount_text)
        if amount is None:
            return _number_error()
        self._core.add_penalty(name, amount)
        _log("штрафов в ядре:", len(self._core.penalties))
        return Result(True, f"Штраф добавлен: {name}")

    def remove_penalty(self, penalty_id):
        if not self._core.remove_penalty(penalty_id):
            return Result(False, "Штраф не найден")
        return Result(True, "Штраф удалён")

    def apply_penalty(self, penalty_id):
        penalty = next((p for p in self.penalties() if p.id == penalty_id), None)
        if penalty is None:
            return Result(False, "Штраф не найден")
        if penalty.amount > self.points:
            # защита от минуса: баланс не должен стать отрицательным
            return Result(
                False,
                f"Нельзя уйти в минус: штраф {penalty.amount}, а поинтов {self.points}",
            )
        if not self._core.penalty(penalty_id):
            return Result(False, "Не удалось применить штраф")
        return Result(True, f"Штраф: -{penalty.amount} поинтов")
