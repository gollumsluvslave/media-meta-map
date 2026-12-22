from xml.etree.ElementTree import fromstring

from mmm.nfo.model import UniqueId
from mmm.nfo.parse import parse_unique_ids


def test_no_uniqueids():
    xml = '<parent></parent>'
    parent = fromstring(xml)
    result = parse_unique_ids(parent)
    assert result == []

def test_multiple_uniqueids():
    xml = '''
    <parent>
        <uniqueid type="tmdb">42</uniqueid>
        <uniqueid type="imdb" default="true">tt0000001</uniqueid>
        <uniqueid type="tvdb" default="true">99</uniqueid>
    </parent>
    '''
    parent = fromstring(xml)
    result = parse_unique_ids(parent)
    expected = [
        UniqueId(id_type='tmdb', id_value='42', is_default=False),
        UniqueId(id_type='imdb', id_value='tt0000001', is_default=True),
        UniqueId(id_type='tvdb', id_value='99', is_default=False),
    ]
    assert result == expected

def test_empty_customid_skipped():
    xml = """
    <parent>
        <customid></customid>
    </parent>
    """
    assert parse_unique_ids(fromstring(xml)) == []


def test_customid_with_type():
    xml = """
    <parent>
        <customid type="imdb" default="true">tt0000001</customid>
        <customid type="tmdb">42</customid>
    </parent>
    """
    assert parse_unique_ids(fromstring(xml)) == [
        UniqueId(id_type="imdb", id_value="tt0000001", is_default=True),
        UniqueId(id_type="tmdb", id_value="42", is_default=False),
    ]


def test_named_source_id_tags():
    xml = """
    <parent>
        <imdbid>tt0000001</imdbid>
        <tmdbid>42</tmdbid>
        <tvdbid>99</tvdbid>
    </parent>
    """
    assert parse_unique_ids(fromstring(xml)) == [
        UniqueId(id_type="imdb", id_value="tt0000001", is_default=False),
        UniqueId(id_type="tmdb", id_value="42", is_default=False),
        UniqueId(id_type="tvdb", id_value="99", is_default=False),
    ]


def test_named_tag_does_not_duplicate_uniqueid():
    xml = """
    <parent>
        <uniqueid type="imdb" default="true">tt0000001</uniqueid>
        <imdbid>tt0000001</imdbid>
    </parent>
    """
    assert parse_unique_ids(fromstring(xml)) == [
        UniqueId(id_type="imdb", id_value="tt0000001", is_default=True),
    ]


def test_uniqueid_no_type_skipped():
    xml = '''
    <parent>
        <uniqueid>42</uniqueid>
    </parent>
    '''
    parent = fromstring(xml)
    result = parse_unique_ids(parent)
    assert result == []
