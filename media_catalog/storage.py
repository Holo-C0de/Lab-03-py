import json
import os
from pathlib import Path

from .catalog import Catalog
from .exceptions import CorruptedFileError, UnsupportedFormatVersionError
from .models import MediaItem

FORMAT_VERSION = 1


def save_catalog(catalog: Catalog, path: str | Path) -> None:
    """
    Атомарно сохраняет каталог в JSON-файл через временный файл.
    При ошибке ничего не меняет => откат
    """
    document = {
        "format_version": FORMAT_VERSION,
        "items": [item.to_dict() for item in catalog],
    }
    # Преобразование пути в удобный путь(с методами для папок и файлов).
    target = Path(path)

    # Создание пути черновика рядом с главным файлом.
    temp = target.with_name(target.name + ".tmp")
    try:
        # Папка, в которой будет лежать файл
        target.parent.mkdir(parents=True, exist_ok=True)
        # .mkdir создание папки если ее нет
        # parents=True для вложенных путей(a/b/c/d)
        # exist_ok=True если папка есть, ошибки не будет

        # Запись информации в черновик
        temp.write_text(
            json.dumps(document, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )  # ensure_ascii=False снятие запрета в json на русские буквы

        os.replace(temp, target)  # замена старого файла на черновик
    except OSError as exc:  # обработка всех ос и жесткого диска
        if temp.exists():
            temp.unlink()
        raise CorruptedFileError(
            f"Не удалось сохранить файл '{target}': {exc}"
        ) from exc


def load_catalog(path: str | Path) -> Catalog:
    """Загружает каталог из JSON-файла с проверкой структуры и версии."""
    target = Path(path)

    try:  # Чтение файла + обработка проблемы доступа и кодировки
        raw_text = target.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise CorruptedFileError(
            f"Не удалось прочитать файл '{target}': {exc}"
        ) from exc

    try:  # json.loads превращает из текста {} в dict, [] в list, числа на int
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise CorruptedFileError(f"Некорректный формат JSON: {exc}") from exc

    if not isinstance(parsed, dict):  # проверка, что в корне Json только словарь
        raise CorruptedFileError("Корень документа должен быть словарём")

    version = parsed.get("format_version")
    if isinstance(version, bool) or not isinstance(version, int):
        raise CorruptedFileError("Неверный тип версии формата")
    if version != FORMAT_VERSION:
        raise UnsupportedFormatVersionError(f"Неподдерживаемая версия: {version}")

    raw_items = parsed.get("items")  # нужен именно список
    if not isinstance(raw_items, list):
        raise CorruptedFileError("Поле items должно быть списком")

    # Проход по каждому словарю(raw_item) из списка raw_items, потом отдача в метод и валидация всех 6 полей
    items = [MediaItem.from_dict(raw_item) for raw_item in raw_items]
    return Catalog(items)  # возвращение нового объекта Catalog. В Catalog.__init__
    # автоматом сработает replace_all, который проверит все id на дубликаты


def load_into(catalog: Catalog, path: str | Path) -> None:
    """Атомарно заменяет содержимое существующего каталога данными из JSON-файла."""
    # Чтение файла, при ошибке старый catalog не изменяетя
    new_catalog = load_catalog(path)
    catalog.replace_all(new_catalog)  # если нет ошибок, замена старого файла на новый
