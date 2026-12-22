import pytest

from mmm.nfo.model import Credit, NfoRecord, NfoType, UniqueId
from mmm.nfo.render import render_nfo


def test_render_nfo_full_movie():
    record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor",
        year=1999,
        releasedate="1999-07-01",
        plot="A fictional harbor story.",
        unique_ids=[
            UniqueId(id_type="imdb", id_value="tt0000001", is_default=True),
            UniqueId(id_type="tmdb", id_value="42"),
        ],
        genres=["Drama", "Comedy"],
        credits=[
            Credit(credit_type="actor", name="Ada Example", role="Captain"),
            Credit(credit_type="director", name="Lee Example"),
            Credit(credit_type="writer", name="Sam Example"),
        ],
    )
    expected_xml = """\
<movie>
  <title>Example Harbor</title>
  <year>1999</year>
  <releasedate>1999-07-01</releasedate>
  <plot>A fictional harbor story.</plot>
  <uniqueid type="imdb" default="true">tt0000001</uniqueid>
  <uniqueid type="tmdb">42</uniqueid>
  <genre>Drama</genre>
  <genre>Comedy</genre>
  <actor>
    <name>Ada Example</name>
    <role>Captain</role>
  </actor>
  <director>Lee Example</director>
  <credits>Sam Example</credits>
</movie>
"""
    assert render_nfo(record) == expected_xml


def test_render_nfo_title_only():
    record = NfoRecord(nfo_type=NfoType.movie, title="Example Harbor")
    expected_xml = """\
<movie>
  <title>Example Harbor</title>
</movie>
"""
    assert render_nfo(record) == expected_xml


def test_render_nfo_escapes_special_characters():
    record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor & Dock",
        plot="A <fictional> story.",
    )
    xml = render_nfo(record)
    assert "<title>Example Harbor &amp; Dock</title>" in xml
    assert "<plot>A &lt;fictional&gt; story.</plot>" in xml


def test_render_nfo_tvshow_raises_value_error():
    record = NfoRecord(nfo_type=NfoType.tvshow, title="Example Harbor")
    with pytest.raises(ValueError, match="out of scope"):
        render_nfo(record)
