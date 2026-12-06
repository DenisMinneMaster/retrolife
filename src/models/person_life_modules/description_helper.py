
def format_value(value, indent=0, include_empty=False):
    """Convertit récursivement une valeur en texte lisible."""

    prefix = " " * indent

    if value is None:
        return prefix + "Non renseigné" if include_empty else ""

    if isinstance(value, bool):
        return prefix + ("Oui" if value else "Non")

    if isinstance(value, dict):
        lines = []

        for key, val in value.items():
            if is_empty(val) and not include_empty:
                continue

            label = key.replace("_", " ").capitalize()
            formatted = format_value(val, indent + 2, include_empty)

            if formatted:
                lines.append(f"{prefix}{label} :")
                lines.append(formatted)

        return "\n".join(lines)

    if isinstance(value, (list, tuple)):
        if not value:
            return prefix + "Aucune information" if include_empty else ""

        lines = []

        for item in value:
            if is_empty(item) and not include_empty:
                continue

            if isinstance(item, (dict, list)):
                formatted = format_value(
                    item,
                    indent + 2,
                    include_empty
                )

                if formatted:
                    lines.append(f"{prefix}-")
                    lines.append(formatted)
            else:
                lines.append(
                    prefix + "- " + str(item)
                )

        return "\n".join(lines)

    return prefix + str(value)


def is_empty(value):
    """Détermine si une valeur est vide."""

    if value is None or value == "":
        return True

    if isinstance(value, (dict, list, tuple)):
        return not value or all(is_empty(v) for v in (
            value.values() if isinstance(value, dict) else value
        ))

    return False


def describe_module(title, data, include_empty=False):
    """
    Génère la description textuelle complète d'un module.
    """

    if hasattr(data, "to_dict"):
        data = data.to_dict()

    if not isinstance(data, dict):
        return ""

    lines = []

    for key, value in data.items():

        if is_empty(value) and not include_empty:
            continue

        label = key.replace("_", " ").capitalize()

        formatted = format_value(
            value,
            indent=2,
            include_empty=include_empty
        )

        if formatted:
            lines.append(f"{label} :")
            lines.append(formatted)

    if not lines:
        return ""

    return title + "\n" + "\n".join(lines)


def format_description(title, data, include_empty=False):
    """
    Génère la description textuelle complète d'un module.
    Compatible avec les appels format_description().
    """

    if hasattr(data, "to_dict"):
        data = data.to_dict()

    if not isinstance(data, dict):
        return ""

    lines = []

    for key, value in data.items():

        if is_empty(value) and not include_empty:
            continue

        label = key.replace("_", " ").capitalize()

        formatted = format_value(
            value,
            indent=2,
            include_empty=include_empty
        )

        if formatted:
            lines.append(f"{label} :")
            lines.append(formatted)

    if not lines:
        return ""

    return title + "\n" + "\n".join(lines)


def describe_module(title, data, include_empty=False):
    """
    Ancien nom conservé pour assurer la compatibilité.
    """

    return format_description(title, data, include_empty)
