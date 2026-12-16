from xml.etree.ElementTree import fromstring

from mmm.nfo.model import Credit
from mmm.nfo.parse import parse_credits


def test_parse_credits():
    xml = """
    <root>
        <director>Lee Example</director>
        <actor>
            <name>Ada Example</name>
            <role>Captain</role>
        </actor>
        <credits>Sam Example</credits>
        <actor>
            <name>Ada Example</name>
        </actor>
    </root>
    """
    root = fromstring(xml)
    credits = parse_credits(root)
    assert credits == [
        Credit(credit_type="director", name="Lee Example"),
        Credit(credit_type="actor", name="Ada Example", role="Captain"),
        Credit(credit_type="writer", name="Sam Example"),
        Credit(credit_type="actor", name="Ada Example", role=None)
    ]
