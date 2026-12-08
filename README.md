# Каталог медиатеки (`media_catalog`)

Пакет для хранения, поиска и безопасной сериализации элементов медиатеки (фильмов, музыки, подкастов и др.) в формат JSON.

## Структура проекта

* `main.py` — интерактивное консольное меню для работы с каталогом.
* `media_catalog/` — основной пакет:
  * `models.py` — неизменяемая модель `MediaItem` (`@dataclass(frozen=True)`) с валидацией полей и сериализацией (`to_dict` / `from_dict`).
  * `catalog.py` — класс `Catalog` для управления коллекцией, поиска и итерации.
  * `storage.py` — функции `save_catalog`, `load_catalog` и `load_into` для работы с JSON-файлами.
  * `exceptions.py` — иерархия предметных исключений (`CatalogError` и наследники).
* `tests/` — модульные тесты (`pytest`):
  * `test_models.py` — проверка валидации полей, неизменяемости (`frozen=True`) и сериализации модели.
  * `test_catalog.py` — проверка добавления, поиска, сортировки при итерации, индекса категорий и обработки ошибок.
  * `test_storage.py` — проверка сохранения/загрузки JSON, проверк

## Особенности реализации и контракты

* **Порядок итерации:** перебор каталога (`for item in catalog`) и методы поиска всегда возвращают элементы в детерминированном порядке — по лексикографическому возрастанию `id`. Итератор работает по снимку ссылок, поэтому удаление элементов во время обхода не вызывает `KeyError`.
* **Сложность операций:**
  * Получение по `id` (`get`, `in`) — `O(1)` за счёт словаря `_items_by_id`.
  * Поиск по категории (`find_by_category`) — `O(k log k)`, где `k` — количество элементов в категории (используется вторичный индекс `_ids_by_category`).
  * Поиск по подстроке названия (`find_by_name`) — регистронезависимый (`casefold`), сложность `O(n log n + n · m)`.
* **Принцип «всё или ничего»:**
  * При загрузке через `load_into` или перезагрузке через `replace_all` сначала валидируются все входные данные; при любой ошибке исходный каталог остаётся без изменений.
  * При сохранении через `save_catalog` запись идёт во временный `.tmp`-файл с последующей подменой основного файла через `os.replace`.
* **Исключения:**
  * `InvalidMediaItemError` — пустые строковые поля, некорректный год или неверный тип объекта.
  * `DuplicateIdError` — попытка добавить дубликат `id`.
  * `ItemNotFoundError` — обращение к несуществующему или нестроковому `id`.
  * `UnsupportedFormatVersionError` — неподдерживаемая версия `format_version` в JSON.
  * `CorruptedFileError` — ошибка чтения/записи файла или нарушение структуры JSON.

## Пример использования

```python
from media_catalog.catalog import Catalog
from media_catalog.models import MediaItem
from media_catalog.storage import load_catalog, save_catalog

catalog = Catalog()
catalog.add(
    MediaItem(
        id="M1",
        name="Ciber",
        category="Фантастика",
        year=2070,
        media_type="movie",
        creator="Chelove4ek 4helovekov",
    )
)

save_catalog(catalog, "data/media.json")
restored = load_catalog("data/media.json")
print(restored.find_by_name("cib"))
```

## Запуск тестов

```bash
pytest -v
```

## Запуск приложения

Для запуска интерактивного меню (добавление, просмотр, сохранение и загрузка каталога) выполните:

```bash
python main.py
```