from xml.etree.ElementTree import Element, fromstring

from mmm.nfo.model import Credit, NfoRecord, NfoType, UniqueId


class NfoParseError(Exception):
    """Custom exception for NFO parsing errors."""

# Plex/Jellyfin sidecars often use named tags instead of (or as well as) uniqueid.
_SOURCE_ID_TAGS = {
    "imdbid": "imdb",
    "tmdbid": "tmdb",
    "tvdbid": "tvdb",
    "imdb": "imdb",
    "tmdb": "tmdb",
    "tvdb": "tvdb",
}


def parse_unique_ids(parent: Element) -> list[UniqueId]:
    unique_ids: list[UniqueId] = []
    seen: set[tuple[str, str]] = set()
    default_set = False

    def _add(id_type: str, id_value: str, is_default: bool) -> None:
        nonlocal default_set
        key = (id_type, id_value)
        if key in seen:
            return
        seen.add(key)
        if is_default and not default_set:
            default_set = True
        else:
            is_default = False
        unique_ids.append(
            UniqueId(id_type=id_type, id_value=id_value, is_default=is_default)
        )

    for child in parent:
        if child.text is None:
            raw = ""
        else:
            raw = child.text.strip()

        if child.tag in ("uniqueid", "customid"):
            id_type = child.get("type")
            if not id_type or not raw:
                continue
            _add(id_type, raw, child.get("default") == "true")
            continue

        mapped = _SOURCE_ID_TAGS.get(child.tag)
        if mapped is None or not raw:
            continue
        _add(mapped, raw, False)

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

    releasedate = element.findtext("releasedate")
    if releasedate is not None:
        releasedate = releasedate.strip() or None

    plot = element.findtext('plot')
    if plot is not None:
        plot = plot.strip() or None

    unique_ids = parse_unique_ids(element)
    genres = parse_genres(element)
    credits = parse_credits(element)

    return NfoRecord(
        nfo_type=NfoType.movie,
        title=title.strip(),
        year=year,
        releasedate=releasedate,
        plot=plot,
        unique_ids=unique_ids,
        genres=genres,
        credits=credits
    )

def parse_nfo_bytes(data: bytes) -> NfoRecord:
    try:
        root = fromstring(data)
    except Exception as e:
        raise NfoParseError(f"Failed to parse XML: {e}")

    if root.tag == 'movie':
        return parse_movie_element(root)
    elif root.tag == 'tvshow':
        raise NfoParseError('TV NFO parsing is out of scope.')
    else:
        raise NfoParseError(f'Unsupported root tag: {root.tag}')
