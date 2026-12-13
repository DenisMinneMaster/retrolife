import re
from collections import defaultdict

ID_PATTERN = r"P_INV_\d+"

# Relation principale : chemin normalisé -> (type, description)
PRIMARY = {
    "origins.parents.father_id": ("père", "père de la personne principale"),
    "origins.parents.mother_id": ("mère", "mère de la personne principale"),
    "health.medical_contacts[].person_id": ("médecin", "professionnel de santé qui suit la personne principale"),
    "social_circle.friends[]": ("ami", "ami proche ou de longue date de la personne principale"),
    "social_circle.neighbors[]": ("voisin", "personne habitant à proximité de la personne principale"),
    "social_circle.colleagues[]": ("collègue", "personne travaillant avec la personne principale"),
    "professional_life.colleagues[]": ("collègue", "personne travaillant avec la personne principale"),
    "social_circle.acquaintances[]": ("connaissance", "relation occasionnelle de la personne principale, sans grande intimité"),
}

# Relations secondaires : chemin normalisé -> fonction(contexte) -> phrase de contrainte
SECONDARY = {
    "travel.past_trips[].companions[]": lambda c: (
        "a voyagé avec la personne principale"
        + (f" à {c['destination']}" if c.get("destination") else "")
        + (f" le {c['date']}" if c.get("date") else "")
        + (f" ({c['mode']})" if c.get("mode") else "")
    ),
    "residence.household_members[]": lambda c: "est cité comme membre du foyer (à vérifier)",
}

# Relations dont le contexte (valeurs voisines) est utile dans la description
CONTEXT_FOR_PRIMARY = {
    "health.medical_contacts[].person_id": lambda c: (
        "nom imposé : " + c["name"] if c.get("name") else ""
    ) + (f" ; fonction : {c['type']}" if c.get("type") else ""),
}

# Relations ignorées (simples mentions, pas de contrainte utile)
IGNORED = ("personality_constraints",)


def find_ids(data, pattern=ID_PATTERN, exclude_prefixes=()):
    """Retourne toutes les occurrences de l'ID : id, path, relation, where, context."""
    rx = re.compile(pattern)
    items = []

    def add(pid, path, where, parent):
        ctx = {}
        if isinstance(parent, dict):
            ctx = {k: v for k, v in parent.items()
                   if isinstance(v, (str, int, float, bool)) and not rx.search(str(v))}
        items.append({
            "id": pid,
            "path": path,
            "relation": re.sub(r"\[\d+\]", "[]", path),
            "where": where,
            "context": ctx,
        })

    def walk(node, path, parent):
        if isinstance(node, dict):
            for k, v in node.items():
                sub = f"{path}.{k}" if path else str(k)
                for pid in rx.findall(str(k)):
                    add(pid, sub, "key", node)
                walk(v, sub, node)
        elif isinstance(node, (list, tuple)):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]", parent)
        elif isinstance(node, str):
            for pid in rx.findall(node):
                add(pid, path, "value", parent)

    walk(data, "", None)

    if exclude_prefixes:
        items = [it for it in items if not it["path"].startswith(tuple(exclude_prefixes))]
    return sorted(items, key=lambda x: (x["id"], x["path"]))


def get_slots(data):
    """
    data : dict complet du personnage principal.
    Retourne {"P_INV_001": (type, description), ...}
    """
    occurrences = find_ids(data, exclude_prefixes=IGNORED)

    by_id = defaultdict(list)
    for o in occurrences:
        by_id[o["id"]].append(o)

    result = {}
    for pid in sorted(by_id):
        occs = by_id[pid]

        # 1. Lien principal : première occurrence connue dans PRIMARY
        primary = next((o for o in occs if o["relation"] in PRIMARY), None)
        if primary:
            link_type, base_desc = PRIMARY[primary["relation"]]
            parts = [base_desc]
            fmt = CONTEXT_FOR_PRIMARY.get(primary["relation"])
            if fmt:
                extra = fmt(primary["context"]).strip(" ;")
                if extra:
                    parts.append(extra)
        else:
            link_type, parts = "inconnu", ["lien non déterminé"]

        # 2. Contraintes secondaires
        for o in occs:
            if o is primary:
                continue
            fn = SECONDARY.get(o["relation"])
            if fn:
                text = fn(o["context"]).strip()
                if text and text not in parts:
                    parts.append(text)

        result[pid] = (link_type, " ; ".join(parts))

    return result


def group_slots(slots, max_batch=8):
    """
    slots     : {"P_INV_001": (type, description), ...}  (sortie de get_slots)
    max_batch : nombre maximum d'emplacements par appel à l'IA

    Retourne une liste de lots, un lot = un appel au prompt :
    {
        "link_type": "ami",
        "link_desc": "ami proche ou de longue date de la personne principale",
        "batch_size": 2,
        "batch_number": 1,
        "batch_total": 1,
        "slots": [{"slot_id": "P_INV_003", "constraint": "a voyagé ... (Train)"}, ...]
    }
    """
    # 1. Regrouper par type de lien
    groups = defaultdict(list)
    for pid in sorted(slots):
        link_type, desc = slots[pid]
        groups[link_type].append((pid, desc))

    batches = []
    for link_type, items in groups.items():
        # Description générique du type = partie avant le premier " ; " du premier élément
        link_desc = items[0][1].split(" ; ")[0]

        # 2. Découper en lots de max_batch
        chunks = [items[i:i + max_batch] for i in range(0, len(items), max_batch)]
        for n, chunk in enumerate(chunks, 1):
            batch_slots = []
            for pid, desc in chunk:
                parts = desc.split(" ; ")
                # ce qui suit la description générique = contraintes propres à l'emplacement
                constraint = " ; ".join(parts[1:])
                batch_slots.append({"slot_id": pid, "constraint": constraint})
            batches.append({
                "link_type": link_type,
                "link_desc": link_desc,
                "batch_size": len(chunk),
                "batch_number": n,
                "batch_total": len(chunks),
                "slots": batch_slots,
            })

    # 3. Ordre stable : parents d'abord, puis le reste
    order = {"père": 0, "mère": 1, "médecin": 2, "ami": 3, "voisin": 4,
             "collègue": 5, "connaissance": 6, "inconnu": 99}
    batches.sort(key=lambda b: (order.get(b["link_type"], 50), b["batch_number"]))
    return batches


def format_slots_section(batch):
    """Texte pour la section « EMPLACEMENTS À REMPLIR » du prompt."""
    lines = []
    for s in batch["slots"]:
        line = f"- {s['slot_id']}"
        if s["constraint"]:
            line += f" : {s['constraint']}"
        lines.append(line)
    return "\n".join(lines)


def batch_variables(batch):
    """Variables du template à partir d'un lot."""
    return {
        "LINK_TYPE": batch["link_type"],
        "LINK_TYPE_DESCRIPTION": batch["link_desc"],
        "BATCH_SIZE": batch["batch_size"],
        "BATCH_NUMBER": batch["batch_number"],
        "BATCH_TOTAL": batch["batch_total"],
        "SLOTS": format_slots_section(batch),
    }

if __name__ == "__main__":
    import json
    with open("base_travail.json", encoding="utf-8") as f:
        data = json.load(f)
    for pid, (t, d) in get_slots(data).items():
        print(f"{pid} -> {t} | {d}")