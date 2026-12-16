from xml.etree.ElementTree import Element

from mmm.nfo.model import Credit, NfoRecord, NfoType, UniqueId


class NfoParseError(Exception):
    """Custom exception for NFO parsing errors."""

def parse_unique_ids(parent: Element) -> list[UniqueId]:
    unique_ids = []
    default_set = False

    for child in parent:
        if child.tag == 'uniqueid':
            id_type = child.get('type')
            if id_type is None:
                continue
            if child.text is None:
                continue
            id_value = child.text.strip()
            if not id_value:
                continue

            is_default = False
            if child.get('default') == 'true' and not default_set:
                is_default = True
                default_set = True

            unique_ids.append(UniqueId(id_type=id_type, id_value=id_value, is_default=is_default))

    return unique_ids


def parse_genres(parent: Element) -> list[str]:
    genres = []

    for child in parent:
        if child.tag == 'genre':
            genre_text = child.text
            if genre_text is not None:
                stripped_genre = genre_text.strip()
                if stripped_genre:
                    genres.append(stripped_genre)

    return genres


def parse_credits(parent: Element) -> list[Credit]:
    credits = []

    for child in parent:
        if child.tag == "actor":
            raw_name = child.findtext("name")
            if raw_name is None:
                raw_name = child.get("name")
            if raw_name is None or not raw_name.strip():
                continue

            raw_role = child.findtext("role")
            if raw_role is None:
                raw_role = child.get("role")
            role = raw_role.strip() if raw_role and raw_role.strip() else None

            credits.append(Credit(credit_type="actor", name=raw_name.strip(), role=role))
        elif child.tag == 'director':
            director_text = child.text
            if director_text is not None:
                stripped_director = director_text.strip()
                if stripped_director:
                    credits.append(Credit(credit_type="director", name=stripped_director))
        elif child.tag == 'credits':
            credits_text = child.text
            if credits_text is not None:
                stripped_credits = credits_text.strip()
                if stripped_credits:
                    credits.append(Credit(credit_type="writer", name=stripped_credits))

    return credits

def parse_movie_element(element: Element) -> NfoRecord:
    if element.tag != 'movie':
        raise NfoParseError("Root tag must be 'movie'.")

    title = element.findtext('title')
    if not title or not title.strip():
        raise NfoParseError("Title is required.")

    year = element.findtext('year')
    if year:
        try:
            year = int(year)
        except ValueError:
            raise NfoParseError("Year must be an integer.")
    else:
        year = None

    plot = element.findtext('plot')
    if plot and not plot.strip():
        plot = None

    unique_ids = parse_unique_ids(element)
    genres = parse_genres(element)
    credits = parse_credits(element)

    return NfoRecord(
        nfo_type=NfoType.movie,
        title=title.strip(),
        year=year,
        plot=plot,
        unique_ids=unique_ids,
        genres=genres,
        credits=credits
    )
