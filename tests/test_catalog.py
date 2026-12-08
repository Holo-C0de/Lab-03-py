import pytest

from media_catalog.catalog import Catalog
from media_catalog.exceptions import (
    DuplicateIdError,
    InvalidMediaItemError,
    ItemNotFoundError,
)
from media_catalog.models import MediaItem


def item(
    item_id="M1",
    name="Ciber",
    category="Фантастика",
    year=2070,
    media_type="movie",
    creator="Chelove4ek 4helovekov",
):
    return MediaItem(
        id=item_id,
        name=name,
        category=category,
        year=year,
        media_type=media_type,
        creator=creator,
    )


# Позитивные тесты
def test_remove_updates_category_index():
    c = Catalog()
    first = item("M1", category="Фантастика")
    second = item("M2", category="Фантастика")

    c.add(first)
    c.add(second)
    c.remove("M1")
    assert c.find_by_category("Фантастика") == [second]


def test_add_get_remove():
    c = Catalog()
    media = item()
    c.add(media)

    assert c.get("M1") is media
    assert len(c) == 1

    c.remove("M1")
    assert len(c) == 0


def test_find_by_category():
    c = Catalog()
    c.add(item("M1", category="Фантастика"))
    c.add(item("M2", category="Фантастика"))
    c.add(item("M3", category="Музыка", media_type="album"))

    assert [i.id for i in c.find_by_category("Фантастика")] == ["M1", "M2"]
    assert [i.id for i in c.find_by_category("Музыка")] == ["M3"]
    assert c.find_by_category("Нет такой") == []


def test_find_by_name_case_insensitive():
    c = Catalog()
    c.add(item("M1", name="Lala"))
    c.add(item("M2", name="Stilicus"))

    assert [i.id for i in c.find_by_name("LALA")] == ["M1"]
    assert [i.id for i in c.find_by_name("lala")] == ["M1"]
    assert [i.id for i in c.find_by_name("stilicus")] == ["M2"]


def test_find_returns_copy():
    c = Catalog()
    c.add(item("M1", category="Что-то нужное"))
    c.add(item("M2", category="Что-то нужное"))

    result = c.find_by_category("Что-то нужное")
    result.clear()
    assert [i.id for i in c.find_by_category("Что-то нужное")]


def test_iteration_sorted_by_id():
    c = Catalog()
    c.add(item("M3"))
    c.add(item("M1"))
    c.add(item("M2"))

    assert [i.id for i in c] == ["M1", "M2", "M3"]
    assert [i.id for i in c] == ["M1", "M2", "M3"]


def test_len_and_contains():
    c = Catalog()
    c.add(item("M1"))
    c.add(item("M2"))

    assert len(c) == 2
    assert "M1" in c
    assert "NOPE" not in c
    assert 123 not in c


# Негативные тесты
def test_duplicate_id():
    c = Catalog()
    c.add(item())
    with pytest.raises(DuplicateIdError):
        c.add(item(name="Другое аудио"))


def test_get_missing():
    c = Catalog()
    with pytest.raises(ItemNotFoundError):
        c.get("NOPE")


def test_remove_missing():
    c = Catalog()
    with pytest.raises(ItemNotFoundError):
        c.remove("NOPE")


def test_add_invalid_type():
    c = Catalog()
    with pytest.raises(InvalidMediaItemError):
        c.add("не объект медиатеки")


def test_replace_all_keeps_old_data_on_error():
    c = Catalog()
    c.add(item("M1"))
    with pytest.raises(DuplicateIdError):
        c.replace_all([item("M2"), item("M2")])
    assert [i.id for i in c] == ["M1"]
