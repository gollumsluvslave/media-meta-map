from xml.etree.ElementTree import fromstring

from mmm.nfo.parse import parse_genres


def test_no_genres():
    xml = "<root></root>"
    root = fromstring(xml)
    assert parse_genres(root) == []

def test_genres_with_blank():
    xml = "<root><genre>Drama</genre><genre></genre><genre>Drama</genre></root>"
    root = fromstring(xml)
    assert parse_genres(root) == ["Drama", "Drama"]
