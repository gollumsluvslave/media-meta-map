import pytest

from mmm.nfo.model import Credit, NfoType
from mmm.nfo.parse import NfoParseError, parse_nfo_bytes


def test_parse_valid_movie_bytes():
    valid_movie_bytes = b"""<?xml version="1.0" encoding="UTF-8"?>
<movie>
    <title>Example Harbor</title>
    <year>2005</year>
    <director>Lee Example</director>
</movie>
"""

    record = parse_nfo_bytes(valid_movie_bytes)

    assert record.nfo_type == NfoType.movie
    assert record.title == "Example Harbor"
    assert record.year == 2005
    assert record.plot is None
    assert record.unique_ids == []
    assert record.genres == []
    assert record.credits == [
        Credit(credit_type="director", name="Lee Example")
    ]

def test_parse_truncated_movie_bytes():
    # Arrange
    truncated_movie_bytes = b"<movie><title>"

    # Act & Assert
    with pytest.raises(NfoParseError):
        parse_nfo_bytes(truncated_movie_bytes)

def test_parse_tvshow_bytes():
    # Arrange
    tvshow_bytes = b"""<?xml version="1.0" encoding="UTF-8"?>
<tvshow>
    <title>Example TV Show</title>
    <season>1</season>
    <episode>1</episode>
</tvshow>
"""

    # Act & Assert
    with pytest.raises(NfoParseError):
        parse_nfo_bytes(tvshow_bytes)
