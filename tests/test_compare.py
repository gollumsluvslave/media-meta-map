import pytest

from mmm.nfo.compare import records_differ
from mmm.nfo.parse import parse_nfo_bytes


@pytest.fixture
def example_harbor_nfo():
    xml1 = b"""<?xml version="1.0" encoding="UTF-8"?>
    <movie>
        <title>Example Harbor</title>
        <year>1999</year>
        <releasedate>1999-01-01</releasedate>
        <plot>A thrilling story</plot>
        <uniqueid type="imdb" default="true">tt1234567</uniqueid>
        <genre>Action</genre>
        <genre>Adventure</genre>
    </movie>
    """
    xml2 = b"""<?xml version="1.0" encoding="UTF-8"?>
    <movie>
        <title>Example Harbor</title>
        <year>1999</year>
        <releasedate>1999-01-01</releasedate>
        <plot>A thrilling story</plot>
        <uniqueid default="true" type="imdb">tt1234567</uniqueid>
        <genre>Action</genre>
        <genre>Adventure</genre>
    </movie>
    """
    record1 = parse_nfo_bytes(xml1)
    record2 = parse_nfo_bytes(xml2)
    return record1, record2

@pytest.fixture
def example_harbor_nfo_with_missing_genre():
    xml1 = b"""<?xml version="1.0" encoding="UTF-8"?>
    <movie>
        <title>Example Harbor</title>
        <year>1999</year>
        <releasedate>1999-01-01</releasedate>
        <plot>A thrilling story</plot>
        <uniqueid type="imdb" default="true">tt1234567</uniqueid>
        <genre>Action</genre>
        <genre>Adventure</genre>
    </movie>
    """
    xml2 = b"""<?xml version="1.0" encoding="UTF-8"?>
    <movie>
        <title>Example Harbor</title>
        <year>1999</year>
        <releasedate>1999-01-01</releasedate>
        <plot>A thrilling story</plot>
        <uniqueid type="imdb" default="true">tt1234567</uniqueid>
        <genre>Action</genre>
    </movie>
    """
    record1 = parse_nfo_bytes(xml1)
    record2 = parse_nfo_bytes(xml2)
    return record1, record2

def test_equal_records(example_harbor_nfo):
    record1, record2 = example_harbor_nfo
    assert records_differ(record1, record2) == []

def test_differing_genres(example_harbor_nfo_with_missing_genre):
    record1, record2 = example_harbor_nfo_with_missing_genre
    assert records_differ(record1, record2) == ["genres"]
