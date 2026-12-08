from collections.abc import Iterable, Iterator

from .exceptions import DuplicateIdError, InvalidMediaItemError, ItemNotFoundError
from .models import MediaItem


class Catalog:
    """Каталог всех элементов медиатеки.
    Порядок итерации: по возрастанию `id`.

    Attributes:
        _items_by_id: Основное хранилище элементов (`dict[str, MediaItem]`).
        _ids_by_category: Индекс категорий для быстрого поиска (`dict[str, set[str]]`).
    """

    def __init__(self, items: Iterable[MediaItem] = ()) -> None:
        """Инициализирует каталог элементов медиатеки.

        Args:
            items: Начальный набор элементов (список, кортеж и т.д.).
        """
        # self: адрес в памяти на каталог всех элементов(классов MediaItem)
        # Словарь {id: MediaItem} — основное хранилище объектов
        self._items_by_id: dict[str, MediaItem] = {}
        # Словарь {жанр: {id1, id2}} — индекс для быстрого поиска по категориям
        self._ids_by_category: dict[str, set[str]] = {}
        # Загрузка стартовых элементов, проверяет id на дубликаты
        self.replace_all(items)

    def add(self, item: object) -> None:
        """Добавляет элемент MediaItem в каталог. DuplicateIdError, если id занят."""
        # Проверка взят ли нужный объект
        if not isinstance(item, MediaItem):
            raise InvalidMediaItemError("Передан не тот объект")
        # Проверка есть ли уже такой id в каталоге
        if item.id in self._items_by_id:
            raise DuplicateIdError(f"{item.id} - уже занят")

        # Запись  объеета по ключу
        self._items_by_id[item.id] = item

        # Запись id в категории, если такой категории нет, создается новая
        # из переменной item.category
        self._ids_by_category.setdefault(item.category, set()).add(item.id)

    def get(self, item_id: str) -> MediaItem:
        """
        Достать запись по`id`
        """
        if not isinstance(item_id, str):
            raise ItemNotFoundError("Некорректный id: ожидалась строка")
        try:
            return self._items_by_id[item_id]
        except KeyError as exc:
            raise ItemNotFoundError(f"Элемент с id '{item_id}' не найден") from exc

    def remove(self, item_id: str) -> None:
        """Удаляет элемент из каталога по его id."""
        # Название категории
        item = self.get(item_id)

        # Удаление id записи из множества id в категории
        category_ids = self._ids_by_category[item.category]
        category_ids.remove(item_id)

        if not category_ids:  # если категория стала пустой
            # Удаление самой категории
            del self._ids_by_category[item.category]
        # Удаление самой записи элемента
        del self._items_by_id[item_id]

    def find_by_category(self, category: str) -> list[MediaItem]:
        """
        Возвращает все элементы указанной категории в порядке возрастания id
        """
        # Защита от ошибок,если в поле будет число или список
        if not isinstance(category, str):
            return []
        # Взятие всех id из выбранной категории
        ids = self._ids_by_category.get(category, set())
        # Взятие названий объектов из нужных записей в отсортиорованном порядке по id
        return [self._items_by_id[item_id] for item_id in sorted(ids)]

    def find_by_name(self, item_name: str) -> list[MediaItem]:
        """
        Поиск и вывод по части названия
        """
        # Защита от ошибок,если в поле будет число или список
        if not isinstance(item_name, str):
            return []
        query = item_name.casefold()
        return [
            self._items_by_id[target_name]
            for target_name in sorted(self._items_by_id)
            if (query) in self._items_by_id[target_name].name.casefold()
        ]

    def replace_all(self, items: Iterable[object]) -> None:
        """
        Все или ничего. При ошибке в одном месте ничего не меняется
        пересобрать данные в каталоге по новым данным(заменяет все данные на новые)

        Сборка данных в два временных словаря, проверяет на дубликаты,
        после прохождения проверки заменяет старые словари на новые
        """
        # Временные словари
        new_by_id: dict[str, MediaItem] = {}
        new_by_category: dict[str, set[str]] = {}

        # Проверка, что даны новые данные, а не набор символов или bool значения
        # сравнивает с структурой класса MediaItem, при не совпадении кидает ошибку
        for item in items:
            if not isinstance(item, MediaItem):
                raise InvalidMediaItemError(
                    f"{item} не является элементом каталога медиатеки"
                )

            # Проверка есть ли такой элемент в каталоге
            if item.id in new_by_id:
                raise DuplicateIdError(f"id {item.id} уже занят")

            new_by_id[item.id] = item
            # Проверка есть ли такая категория уже, если нет, создает ее и заполняет id
            new_by_category.setdefault(item.category, set()).add(item.id)

        # Перезапись словарей id и категорий на новые
        self._ids_by_category = new_by_category
        self._items_by_id = new_by_id

    def __len__(self) -> int:
        """Подсчет количества элементов в каталоге + функция len(catalog)."""
        return len(self._items_by_id)

    def __contains__(self, item_id: object) -> bool:
        """Проверка наличия элемента по id"""
        # isinstance защищает от падения с TypeError, если передан нехешируемый тип (список)
        return isinstance(item_id, str) and item_id in self._items_by_id

    def __iter__(self) -> Iterator[MediaItem]:
        """Перебор каталога через for по возрастанию id."""
        # без yield т.к для его использования его нужно защитить от KeyError
        # отдает элементы в отсортированном списке
        # iter позволяет брать по одному элементу из списка
        return iter(
            [self._items_by_id[item_id] for item_id in sorted(self._items_by_id)]
        )
