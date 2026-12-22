from xml.etree.ElementTree import Element, SubElement, indent, tostring

from mmm.nfo.model import NfoRecord, NfoType


def render_nfo(record: NfoRecord) -> str:
    if record.nfo_type is NfoType.tvshow:
        raise ValueError("TV NFO is out of scope for this spike")

    root = Element("movie")

    # Add title
    title = SubElement(root, "title")
    title.text = record.title

    # Add year if not None
    if record.year is not None:
        year = SubElement(root, "year")
        year.text = str(record.year)

    # Add releasedate if not None
    if record.releasedate is not None:
        releasedate = SubElement(root, "releasedate")
        releasedate.text = record.releasedate

    # Add plot if not None
    if record.plot is not None:
        plot = SubElement(root, "plot")
        plot.text = record.plot

    # Add uniqueid elements
    for unique_id in record.unique_ids:
        attrs = {"type": unique_id.id_type}
        if unique_id.is_default:
            attrs["default"] = "true"
        uniqueid = SubElement(root, "uniqueid", attrs)
        uniqueid.text = unique_id.id_value

    # Add genre elements
    for genre in record.genres:
        genre_elem = SubElement(root, "genre")
        genre_elem.text = genre

    # Add credits
    for credit in record.credits:
        if credit.credit_type == "actor":
            actor = SubElement(root, "actor")
            name = SubElement(actor, "name")
            name.text = credit.name
            if credit.role is not None:
                role = SubElement(actor, "role")
                role.text = credit.role
        elif credit.credit_type == "director":
            director = SubElement(root, "director")
            director.text = credit.name
        elif credit.credit_type == "writer":
            writer = SubElement(root, "credits")
            writer.text = credit.name

    indent(root, space="  ")
    return tostring(root, encoding="unicode") + "\n"
