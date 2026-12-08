from dataclasses import dataclass

from .exceptions import InvalidMediaItemError


def _validate_non_empty_data_str(obj: object, field_name: str) -> str:
    """
    Проверяет, что значение — непустая строка, и возвращает её.

    Args:
        obj: ссылка на объект, чьи поля проверяются
        field_name: имя поля объекта

    Raises:
        InvalidMediaItemError: если значение не `str` или строка пуста
    """
    if not isinstance(obj, str) or not obj.strip():
        raise InvalidMediaItemError(f"{field_name} должен быть непустой строкой")
    return obj


def _validate_positive_year_int(year: object, field_name: str) -> int:
    """
    Проверяет, что год выпуска `int` и `> 0`

    Args:
        year: год, заранее передаётся через `self.year`
        field_name: имя поля в классе

    Raises:
        InvalidMediaItemError: если год `bool` или `<= 0`
    """
    if isinstance(year, bool) or not isinstance(year, int):
        raise InvalidMediaItemError(f"{field_name} должен быть целым числом")
    if year <= 0:
        raise InvalidMediaItemError(f"{field_name} должен быть положительным числом")
    return year


@dataclass(frozen=True)
class MediaItem:
    """Модель элемента медиатеки.

    Attributes:
        id: Уникальный идентификатор.
        name: Название произведения.
        category: Жанр.
        year: Год выпуска.
        media_type: Вид контента (видео, альбом, подкаст и т.д.).
        creator: Автор, режиссёр или исполнитель.

    Raises:
        InvalidMediaItemError: `__post_init__` бросает `InvalidMediaItemError`, если какое-либо
            строковое поле пустое или год выпуска некорректен.

    Notes:
        Уникальность `id` проверяется в `Catalog`.

        MediaItem: является локальной записью, она не видит другие записи.
    """

    id: str
    name: str
    category: str
    year: int
    media_type: str
    creator: str

    def __post_init__(self) -> None:
        """
        Производит валидацию и проверку наличия обязательных полей через функции валидации.
        """
        for key in ("id", "name", "category", "media_type", "creator"):
            _validate_non_empty_data_str(getattr(self, key), key)
        _validate_positive_year_int(self.year, "year")

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "year": self.year,
            "media_type": self.media_type,
            "creator": self.creator,
        }

    @classmethod
    def from_dict(cls, data: object) -> "MediaItem":
        """
        Принимает сырой словарь из  Json файла, валидирует его,
        после превращает в MediaItem
        """
        if not isinstance(data, dict):
            raise InvalidMediaItemError("Ожидался словарь с данными элемента")
        # Словарь с еще не известными типами ключей и значений
        raw_data: dict[object, object] = data
        # Обязательные ключи
        required = ("id", "name", "category", "year", "media_type", "creator")

        miss_key: list[str] = []
        for key in required:
            if key not in raw_data:
                miss_key.append(key)
        if miss_key:
            raise InvalidMediaItemError(
                f"Пропущены обязательные поля: {', '.join(miss_key)}"
            )

        return cls(
            id=_validate_non_empty_data_str(raw_data["id"], "id"),
            name=_validate_non_empty_data_str(raw_data["name"], "name"),
            category=_validate_non_empty_data_str(raw_data["category"], "category"),
            year=_validate_positive_year_int(raw_data["year"], "year"),
            media_type=_validate_non_empty_data_str(
                raw_data["media_type"], "media_type"
            ),
            creator=_validate_non_empty_data_str(raw_data["creator"], "creator"),
        )
