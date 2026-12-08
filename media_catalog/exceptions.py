class CatalogError(Exception):
    """Базовое исключение предметной области каталога."""


class InvalidMediaItemError(CatalogError):
    """Некорректный элемент медиатеки."""


class DuplicateIdError(CatalogError):
    """Элемент с таким id уже существует."""


class ItemNotFoundError(CatalogError):
    """Элемент с указанным id не найден."""


class UnsupportedFormatVersionError(CatalogError):
    """Версия формата JSON не поддерживается."""


class CorruptedFileError(CatalogError):
    """Файл повреждён или имеет неверную структуру."""
