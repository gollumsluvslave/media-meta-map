from xml.etree.ElementTree import fromstring

import pytest

from mmm.nfo.model import Credit, NfoType, UniqueId
from mmm.nfo.parse import NfoParseError, parse_movie_element


def test_parse_movie_full():
    xml = '''
    <movie>
        <title>Harbor</title>
        <year>1999</year>
        <plot>A family drama set in a Chinese community.</plot>
        <uniqueid type="imdb">tt0119217</uniqueid>
        <uniqueid type="tmdb" default="true">500</uniqueid>
        <genre>Drama</genre>
        <actor>
            <name>Ada</name>
            <role>Lee</role>
        </actor>
        <actor>
            <name>Lee</name>
            <role>Sam</role>
        </actor>
        <director>Jessica Yu</director>
        <credits>Samuel L. Jackson</credits>
    </movie>
    '''
    element = fromstring(xml)
    record = parse_movie_element(element)
    assert record.nfo_type == NfoType.movie
    assert record.title == "Harbor"
    assert record.year == 1999
    assert record.releasedate is None
    assert record.plot == "A family drama set in a Chinese community."
    assert record.unique_ids == [UniqueId(id_type="imdb", id_value="tt0119217", is_default=False), UniqueId(id_type="tmdb", id_value="500", is_default=True)]
    assert record.genres == ["Drama"]
    assert record.credits == [Credit(credit_type="actor", name="Ada", role="Lee"), Credit(credit_type="actor", name="Lee", role="Sam"), Credit(credit_type="director", name="Jessica Yu"), Credit(credit_type="writer", name="Samuel L. Jackson", role=None)]


def test_parse_movie_title_only():
    xml = '''
    <movie>
        <title>Harbor</title>
    </movie>
    '''
    element = fromstring(xml)
    record = parse_movie_element(element)
    assert record.title == "Harbor"
    assert record.year is None
    assert record.releasedate is None
    assert record.plot is None
    assert record.unique_ids == []
    assert record.genres == []
    assert record.credits == []


def test_parse_movie_missing_title():
    xml = '''
    <movie>
        <year>1999</year>
    </movie>
    '''
    element = fromstring(xml)
    with pytest.raises(NfoParseError):
        parse_movie_element(element)


def test_parse_movie_year_not_int():
    xml = '''
    <movie>
        <title>Harbor</title>
        <year>not a number</year>
    </movie>
    '''
    element = fromstring(xml)
    with pytest.raises(NfoParseError):
        parse_movie_element(element)


def test_parse_movie_plex_shaped_releasedate():
    xml = """
    <movie xsi="http://www.w3.org/2001/XMLSchema-instance" xsd="http://www.w3.org/2001/XMLSchema">
        <customid></customid>
        <studio>Example Studio</studio>
        <title>Example Harbor</title>
        <plot>A fictional harbor story.</plot>
        <year>2026</year>
        <runtime>2488791</runtime>
        <releasedate>2026-11-03</releasedate>
        <genre>Drama</genre>
        <genre>Comedy</genre>
        <actor>
            <name>Ada Example</name>
            <thumb>http://example.invalid/ada.jpg</thumb>
            <role></role>
        </actor>
        <actor>
            <name>Lee Example</name>
        </actor>
    </movie>
    """
    record = parse_movie_element(fromstring(xml))
    assert record.title == "Example Harbor"
    assert record.year == 2026
    assert record.releasedate == "2026-11-03"
    assert record.plot == "A fictional harbor story."
    assert record.genres == ["Drama", "Comedy"]
    assert record.credits == [
        Credit(credit_type="actor", name="Ada Example", role=None),
        Credit(credit_type="actor", name="Lee Example", role=None),
    ]
    assert record.unique_ids == []


def test_parse_movie_blank_releasedate():
    xml = """
    <movie>
        <title>Example Harbor</title>
        <releasedate>   </releasedate>
    </movie>
    """
    record = parse_movie_element(fromstring(xml))
    assert record.releasedate is None


def test_parse_movie_tvshow_root():
    xml = '''
    <tvshow>
        <title>Harbor</title>
        <year>1999</year>
    </tvshow>
    '''
    element = fromstring(xml)
    with pytest.raises(NfoParseError):
        parse_movie_element(element)
