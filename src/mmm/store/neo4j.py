from mmm.nfo.model import NfoRecord, item_key


def project_nfo(session, record: NfoRecord) -> None:
    item_key_str = item_key(record)
    query = f"""
    MERGE (item:NfoItem {{item_key: '{item_key_str}'}})
    SET item.nfo_type = '{record.nfo_type.value}',
        item.title = '{record.title}',
        item.year = {record.year},
        item.releasedate = '{record.releasedate}',
        item.plot = '{record.plot}'

    WITH item
    UNWIND $unique_ids AS id
    MERGE (ext:ExternalId {{id_type: id.id_type, id_value: id.id_value}})
    MERGE (item)-[:HAS_ID {{is_default: id.is_default}}]->(ext)
    """
    session.run(query, unique_ids=record.unique_ids)
