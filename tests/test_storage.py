import json

import pytest

from media_catalog.catalog import Catalog
from media_catalog.exceptions import (
    CorruptedFileError,
    InvalidMediaItemError,
    ItemNotFoundError,
    UnsupportedFormatVersionError,
)
from media_catalog.models import MediaItem
from media_catalog.storage import load_catalog, load_into, save_catalog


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
def test_json_round_trip(tmp_path):
    c = Catalog()
    c.add(item("M1", name="La"))
    c.add(item("M2", name="Stilicus"))

    path = tmp_path / "media.json"
    save_catalog(c, path)

    loaded = load_catalog(path)
    assert [i.id for i in loaded] == ["M1", "M2"]
    assert [a.to_dict() for a in c] == [b.to_dict() for b in loaded]


# Негативные тесты
def test_unknown_version(tmp_path):
    path = tmp_path / "media.json"
    path.write_text(json.dumps({"format_version": 999, "items": []}), encoding="utf-8")

    with pytest.raises(UnsupportedFormatVersionError):
        load_catalog(path)


def test_corrupted_json(tmp_path):
    path = tmp_path / "media.json"
    path.write_text("{bad json", encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_missing_file(tmp_path):
    path = tmp_path / "missing.json"

    with pytest.raises(CorruptedFileError):
        load_catalog(path)


# Атомарная загрузка
def test_atomic_load(tmp_path):
    c = Catalog()
    c.add(item("KEEP", name="Старый"))

    bad_item = item("BAD").to_dict()
    bad_item["year"] = 0

    path = tmp_path / "media.json"
    path.write_text(
        json.dumps(
            {
                "format_version": 1,
                "items": [item("NEW").to_dict(), bad_item],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    with pytest.raises(InvalidMediaItemError):
        load_into(c, path)

    assert len(c) == 1
    assert c.get("KEEP").id == "KEEP"
    with pytest.raises(ItemNotFoundError):
        c.get("NEW")
