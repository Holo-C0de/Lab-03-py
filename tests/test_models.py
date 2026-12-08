import pytest

from media_catalog.exceptions import InvalidMediaItemError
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
def test_valid_item_created():
    media = item()
    assert media.id == "M1"
    assert media.year == 2070


def test_dict_round_trip():
    media = item()
    restored = MediaItem.from_dict(media.to_dict())
    assert restored == media


# Негативные тесты
@pytest.mark.parametrize(
    "kwargs",
    [
        {"year": 0},
        {"year": -1},
        {"year": True},
        {"year": "2070"},
        {"name": ""},
        {"name": "   "},
        {"item_id": ""},
        {"creator": ""},
        {"media_type": ""},
    ],
)
def test_invalid_item_raises(kwargs):
    with pytest.raises(InvalidMediaItemError):
        item(**kwargs)


def test_frozen_prevents_mutation():
    media = item()
    with pytest.raises(AttributeError):
        media.year = 100  # type: ignore
