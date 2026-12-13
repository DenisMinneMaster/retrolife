import json
import re
from datetime import date

ID_RE = re.compile(r"P_INV_\d{3}")
DATE_RE = re.compile(r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$")

REQUIRED_FIELDS = ("person_id", "first_name", "last_name", "gender", "birth_date",
                   "relation_code", "relation_start_date", "relation_end_date", "notes")
NON_EMPTY_FIELDS = ("first_name", "last_name", "gender", "birth_date",
                    "relation_code", "relation_start_date")

# zone du profil -> code attendu
ZONE_CODES = {
    "origins.parents.father_id": "FATHER",
    "origins.parents.mother_id": "MOTHER",
    "origins.siblings": "SIBLING",
    "family.spouse_id": "SPOUSE",
    "family.children": "CHILD",
    "relationships.current_relationship": "SPOUSE",
    "relationships.romantic_history": "SPOUSE",
    "relationships.previous_relationships": "SPOUSE",
    "social_circle.friends": "FRIEND",
    "social_circle.colleagues": "COLLEAGUE",
    "social_circle.neighbors": "NEIGHBOR",
    "social_circle.acquaintances": "ACQUAINTANCE",
    "professional_life.colleagues": "COLLEAGUE",
    "health.medical_contacts": "OTHER",
    "administrative_life.administrative_contacts": "OTHER",
}


def parse_date(value):
    """'AAAA', 'AAAA-MM' ou 'AAAA-MM-JJ' -> date (champs manquants = 1).
    Renvoie None si le format ou la date est invalide."""
    if not isinstance(value, str):
        return None
    m = DATE_RE.match(value)
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2) or 1), int(m.group(3) or 1)
    try:
        return date(y, mo, d)
    except ValueError:
        return None


def _walk(node, path=""):
    """Génère (chemin sans index, texte) pour chaque chaîne du JSON."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _walk(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for v in node:
            yield from _walk(v, path)
    elif isinstance(node, str):
        yield path, node


def validate_persons(persons, allowed_codes, period_start=None, period_end=None, profile=None):
    """Valide la liste invented_persons.

    persons       : liste de dicts (contenu de invented_persons)
    allowed_codes : ensemble des codes de relation autorisés
    period_start / period_end : 'AAAA' ou 'AAAA-MM-JJ' (optionnels)
    profile       : profil complet SANS retirer invented_persons (optionnel,
                    active les contrôles croisés)

    Renvoie (errors, warnings) : errors = à corriger, warnings = à relire.
    """
    errors, warnings = [], []

    if not isinstance(persons, list):
        return ["invented_persons doit être une liste"], []

    p_start = parse_date(period_start) if period_start else None
    p_end = parse_date(period_end) if period_end else None
    if period_start and not p_start:
        errors.append(f"period_start invalide : {period_start!r}")
    if period_end and not p_end:
        errors.append(f"period_end invalide : {period_end!r}")

    main_birth = None
    if profile:
        main_birth = parse_date(profile.get("identity", {}).get("birth", {}).get("date"))

    by_id, seen = {}, set()

    for i, p in enumerate(persons):
        label = f"invented_persons[{i}]"

        # --- structure ---
        if not isinstance(p, dict):
            errors.append(f"{label}: doit être un objet, trouvé {type(p).__name__}")
            continue

        pid = p.get("person_id")
        if isinstance(pid, str):
            label = pid
        if not isinstance(pid, str) or not ID_RE.fullmatch(pid):
            errors.append(f"{label}: person_id invalide {pid!r} (format P_INV_XXX)")
            continue
        if pid in seen:
            errors.append(f"{pid}: doublon")
            continue
        seen.add(pid)
        by_id[pid] = p

        missing = [f for f in REQUIRED_FIELDS if f not in p]
        extra = [f for f in p if f not in REQUIRED_FIELDS]
        if missing:
            errors.append(f"{pid}: champs manquants {missing}")
        if extra:
            warnings.append(f"{pid}: champs non prévus {extra}")

        # --- champs obligatoires non vides ---
        for f in NON_EMPTY_FIELDS:
            v = p.get(f)
            if v is None or (isinstance(v, str) and not v.strip()):
                errors.append(f"{pid}: champ {f} vide")

        # --- code de relation ---
        code = p.get("relation_code")
        if code and code not in allowed_codes:
            errors.append(f"{pid}: relation_code invalide {code!r}")
        if code == "OTHER" and not (p.get("notes") or "").strip():
            warnings.append(f"{pid}: code OTHER sans explication dans notes")

        # --- dates : format ---
        dates = {}
        for f in ("birth_date", "relation_start_date", "relation_end_date"):
            v = p.get(f)
            if v in (None, ""):
                continue
            d = parse_date(v)
            if d is None:
                errors.append(f"{pid}: {f} invalide {v!r} (AAAA, AAAA-MM ou AAAA-MM-JJ)")
            else:
                dates[f] = d

        birth = dates.get("birth_date")
        start = dates.get("relation_start_date")
        end = dates.get("relation_end_date")

        # --- dates : cohérence ---
        if start and end and end < start:
            errors.append(f"{pid}: relation_end_date antérieure à relation_start_date")
        if p_end:
            for f, d in (("birth_date", birth), ("relation_start_date", start),
                         ("relation_end_date", end)):
                if d and d > p_end:
                    errors.append(f"{pid}: {f} {p.get(f)} postérieure à la fin de période {period_end}")
        if p_start and end and end < p_start:
            warnings.append(f"{pid}: relation terminée avant le début de la période")

        # --- dates : cohérence avec le personnage principal ---
        if main_birth and birth:
            gap = (main_birth - birth).days / 365.25
            if code in ("FATHER", "MOTHER") and gap < 15:
                warnings.append(f"{pid}: {code} né(e) seulement {gap:.0f} ans avant le personnage")
            if code == "GRANDPARENT" and gap < 30:
                warnings.append(f"{pid}: GRANDPARENT né(e) seulement {gap:.0f} ans avant le personnage")
            if code == "CHILD" and gap > -15:
                warnings.append(f"{pid}: CHILD né(e) moins de 15 ans après le personnage")
            if code in ("FATHER", "MOTHER") and start and start < birth:
                warnings.append(f"{pid}: relation commencée avant sa propre naissance")

    # --- numérotation continue ---
    nums = sorted(int(i[-3:]) for i in by_id)
    if nums and nums != list(range(1, len(nums) + 1)):
        warnings.append("numérotation P_INV non continue (trous ou départ différent de 001)")

    # --- contrôles croisés avec le profil ---
    if profile:
        body = {k: v for k, v in profile.items() if k != "invented_persons"}
        used, zones_by_id = set(), {}

        for path, text in _walk(body):
            for found in ID_RE.findall(text):
                used.add(found)
                if path in ZONE_CODES:
                    if text.strip() != found:
                        errors.append(f"{path}: doit contenir uniquement l'identifiant, pas {text!r}")
                    zones_by_id.setdefault(found, set()).add(path)

        if used - set(by_id):
            errors.append(f"utilisés dans le profil mais non listés : {sorted(used - set(by_id))}")
        if set(by_id) - used:
            errors.append(f"listés mais jamais utilisés dans le profil : {sorted(set(by_id) - used)}")

        for pid, zones in zones_by_id.items():
            expected = {ZONE_CODES[z] for z in zones}
            code = by_id.get(pid, {}).get("relation_code")
            if code and code not in expected:
                warnings.append(f"{pid}: code {code} mais présent dans {sorted(zones)}")

        # nom complet cité sans identifiant
        for pid, p in by_id.items():
            full = f"{p.get('first_name') or ''} {p.get('last_name') or ''}".strip()
            if not full:
                continue
            for path, text in _walk(body):
                if full in text and pid not in text:
                    warnings.append(f"{pid}: nom '{full}' cité sans identifiant dans {path}")

    return errors, warnings