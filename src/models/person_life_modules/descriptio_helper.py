
def clean_value(value):
    """Convertit une valeur en texte lisible."""

    if value is None or value == "":
        return ""

    if isinstance(value, bool):
        return "oui" if value else "non"

    if isinstance(value, list):
        return ", ".join(
            clean_value(item) for item in value if clean_value(item)
        )

    if isinstance(value, dict):
        return "; ".join(
            f"{key.replace('_', ' ')} : {clean_value(val)}"
            for key, val in value.items()
            if clean_value(val)
        )

    return str(value)


def describe_fields(data, labels=None, excluded=None):
    """
    Génère une liste de phrases à partir d'un dictionnaire.

    labels permet de personnaliser les noms des champs.
    excluded permet d'ignorer certains champs.
    """

    labels = labels or {}
    excluded = excluded or []

    descriptions = []

    for key, value in data.items():

        if key in excluded:
            continue

        text = clean_value(value)

        if not text:
            continue

        label = labels.get(
            key,
            key.replace("_", " ")
        )

        descriptions.append(f"{label} : {text}.")

    return descriptions


def format_description(title, paragraphs):
    """Assemble une description de module."""

    paragraphs = [
        paragraph.strip()
        for paragraph in paragraphs
        if paragraph and paragraph.strip()
    ]

    if not paragraphs:
        return ""

    return title + "\n" + "\n".join(paragraphs)

