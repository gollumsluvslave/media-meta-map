from mmm.nfo.model import NfoRecord


def canonical_nfo(record: NfoRecord) -> dict:
    return {
        'nfo_type': record.nfo_type.value,
        'title': record.title,
        'year': record.year,
        'releasedate': record.releasedate,
        'plot': record.plot,
        'unique_ids': [(uid.id_type, uid.id_value, uid.is_default) for uid in record.unique_ids],
        'genres': record.genres,
        'credits': [(credit.credit_type, credit.name, credit.role) for credit in record.credits]
    }

def records_differ(left: NfoRecord, right: NfoRecord) -> list[str]:
    left_canonical = canonical_nfo(left)
    right_canonical = canonical_nfo(right)

    return sorted(
        [key for key in left_canonical if left_canonical[key] != right_canonical[key]]
    )
