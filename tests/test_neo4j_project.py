import os

import pytest

from mmm.nfo.model import NfoRecord, NfoType, UniqueId, item_key
from mmm.store.neo4j import project_nfo

# Skip the test if environment variables are not set
pytestmark = pytest.mark.skipif(
    not all([
        os.getenv('MMM_NEO4J_URI'),
        os.getenv('MMM_NEO4J_USER'),
        os.getenv('MMM_NEO4J_PASSWORD')
    ]),
    reason="Neo4j connection environment variables are not set"
)

def test_project_nfo(neo4j_session):
    # Create a sample NfoRecord
    record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Inception",
        year=2010,
        releasedate="2010-07-16",
        plot="A thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task of planting an idea into the mind of a CEO.",
        unique_ids=[
            UniqueId(id_type="imdb", id_value="tt1375666", is_default=True),
            UniqueId(id_type="tmdb", id_value="27205")
        ]
    )

    # Call the project_nfo function
    project_nfo(neo4j_session, record)

    # Add assertions to verify the data in the database
    result = neo4j_session.run(
        "MATCH (item:NfoItem {item_key: $item_key}) RETURN item, item.nfo_type, item.title, item.year, item.releasedate, item.plot",
        item_key=item_key(record)
    )
    item = result.single()
    assert item is not None
    assert item["item"].get("nfo_type") == record.nfo_type.value
    assert item["item"].get("title") == record.title
    assert item["item"].get("year") == record.year
    assert item["item"].get("releasedate") == record.releasedate
    assert item["item"].get("plot") == record.plot

    # Check the relationships
    result = neo4j_session.run(
        "MATCH (item:NfoItem {item_key: $item_key})-[:HAS_ID]->(ext:ExternalId) RETURN ext.id_type, ext.id_value, item-HAS_ID->ext.is_default",
        item_key=item_key(record)
    )
    for record in result:
        ext = record.get("ext")
        relationship = record.get("item-HAS_ID->ext.is_default")
        assert ext.get("id_type") in [id.id_type for id in record.unique_ids]
        assert ext.get("id_value") in [id.id_value for id in record.unique_ids]
        assert relationship.get("is_default") == any(id.is_default for id in record.unique_ids if id.id_type == ext.get("id_type") and id.id_value == ext.get("id_value"))
