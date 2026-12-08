import json
import re
from dataclasses import dataclass, field

from relation_spec import (
    LINK_REGISTRY,
    DOCUMENT_CATEGORIES,
    TOPIC_CATEGORIES,
    MACHINE_ROLES,
)

# ------------------------------------------------------------
# Valeurs autorisées par le format
# ------------------------------------------------------------
STATUSES = {"ACTIVE", "DISTANT", "ESTRANGED", "BROKEN", "DECEASED"}
TONES = {"WARM", "AFFECTIONATE", "FORMAL", "RESPECTFUL", "COLD",
         "TENSE", "CONFLICTUAL", "DEPENDENT"}
PRONOUNS = {"TU", "VOUS"}
FREQUENCIES = {"DAILY", "WEEKLY", "MONTHLY", "QUARTERLY", "YEARLY", "RARE", "NEVER"}
CHANNELS = {"VISIT", "LETTER", "GREETING_CARD", "PHONE", "EMAIL",
            "INSTANT_MESSAGING", "FORUM", "NONE"}
INTERNET_CHANNELS = {"EMAIL", "INSTANT_MESSAGING", "FORUM"}
CONTACT_DETAILS = {"POSTAL_ADDRESS", "EMAIL", "PHONE"}
IMPORTANCES = {"NONE", "RARE", "REGULAR", "MAJOR"}
DOC_COUNT = {"NONE": (0, 0), "RARE": (0, 1), "REGULAR": (1, 2), "MAJOR": (2, 3)}

ALL_TOPICS = set().union(*TOPIC_CATEGORIES.values())

START_RE = re.compile(r"^(\d{4})(?:-(0[1-9]|1[0-2]))?$")


@dataclass
class RelationshipValidationResult:
    contacts: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def report(self) -> str:
        lines = [f"ERREUR  : {e}" for e in self.errors]
        lines += [f"AVERTIS.: {w}" for w in self.warnings]
        return "\n".join(lines) or "OK"


# ------------------------------------------------------------
# Utilitaires
# ------------------------------------------------------------
def parse_response(raw: str):
    """Parse la réponse brute du LLM (tolère les balises markdown)."""
    text = raw.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def _full_name(person: dict) -> str:
    """Nom complet, que le modèle ait produit name_hint ou first_name/last_name."""
    if person.get("name_hint"):
        return person["name_hint"].strip()
    return f"{person.get('first_name', '')} {person.get('last_name', '')}".strip()


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def _check_enum(errors, where, value, allowed, label):
    if value not in allowed:
        errors.append(f"{where}: {label} invalide ({value!r}), attendu parmi {sorted(allowed)}")


def _check_list(errors, where, value, allowed, label, max_len=None, min_len=0):
    if not isinstance(value, list):
        errors.append(f"{where}: {label} doit être une liste")
        return []
    bad = [v for v in value if v not in allowed]
    if bad:
        errors.append(f"{where}: {label} contient des valeurs inconnues {bad}")
    if len(value) != len(set(map(str, value))):
        errors.append(f"{where}: {label} contient des doublons")
    if max_len is not None and len(value) > max_len:
        errors.append(f"{where}: {label} limité à {max_len} valeurs ({len(value)} reçues)")
    if len(value) < min_len:
        errors.append(f"{where}: {label} doit avoir au moins {min_len} valeur(s)")
    return value


# ------------------------------------------------------------
# Validation d'un contact
# ------------------------------------------------------------
def _validate_contact(c, idx, slot, ctx, errors, warnings):
    sid = c.get("slot_id", f"#{idx}") if isinstance(c, dict) else f"#{idx}"
    w = f"[{sid}]"

    if not isinstance(c, dict):
        errors.append(f"{w}: l'élément n'est pas un objet")
        return

    spec = ctx["spec"]
    period_end = ctx["period_end_year"]
    owner_birth = ctx["owner_birth_year"]

    # --- person ---------------------------------------------------
    p = c.get("person")
    if not isinstance(p, dict):
        errors.append(f"{w}: 'person' manquant")
        return

    name = _full_name(p)
    if not name or len(name.split()) < 2:
        errors.append(f"{w}: nom/prénom manquant ou incomplet ({name!r})")

    _check_enum(errors, w, p.get("sex"), {"M", "F"}, "person.sex")

    by = p.get("birth_year")
    if not isinstance(by, int) or isinstance(by, bool):
        errors.append(f"{w}: person.birth_year doit être un entier")
        by = None
    else:
        lo = owner_birth + spec["age"][0]
        hi = owner_birth + spec["age"][1]
        if not lo <= by <= hi:
            errors.append(f"{w}: birth_year {by} hors de la plage plausible {lo}-{hi}")
        if by > period_end:
            errors.append(f"{w}: né après la fin de la période ({by} > {period_end})")

    for key in ("residence_hint", "description"):
        if not isinstance(p.get(key), str) or not p[key].strip():
            errors.append(f"{w}: person.{key} manquant")
    if isinstance(p.get("description"), str) and len(p["description"]) > 400:
        warnings.append(f"{w}: description longue ({len(p['description'])} caractères)")

    # Nom imposé par l'emplacement
    if slot:
        imposed = f"{slot.get('first_name', '')} {slot.get('last_name', '')}".strip()
        if imposed and _norm(imposed) != _norm(name):
            errors.append(f"{w}: nom imposé {imposed!r} non respecté (reçu {name!r})")

    # Nom de famille partagé pour les liens par le sang
    if spec["surname"] and ctx.get("owner_last_name") and name:
        if _norm(name.split()[-1]) != _norm(ctx["owner_last_name"]):
            warnings.append(f"{w}: nom de famille différent de la personne principale")

    # Doublon avec les personnes déjà créées
    if _norm(name) in ctx["already"]:
        errors.append(f"{w}: {name!r} existe déjà dans les personnes créées")

    # --- link -----------------------------------------------------
    l = c.get("link")
    if not isinstance(l, dict):
        errors.append(f"{w}: 'link' manquant")
        return

    if l.get("type") != ctx["link_type"]:
        errors.append(f"{w}: link.type {l.get('type')!r} ? {ctx['link_type']!r}")

    _check_list(errors, f"{w} link", l.get("qualifiers", []),
                set(spec["qualifiers"]), "qualifiers", max_len=2)

    status = l.get("status")
    _check_enum(errors, w, status, STATUSES, "link.status")
    _check_enum(errors, w, l.get("tone"), TONES, "link.tone")

    cl = l.get("closeness")
    if not isinstance(cl, int) or isinstance(cl, bool) or not 1 <= cl <= 5:
        errors.append(f"{w}: link.closeness doit être un entier de 1 à 5 ({cl!r})")

    start = l.get("start")
    m = START_RE.match(str(start)) if start is not None else None
    if not m:
        errors.append(f"{w}: link.start invalide ({start!r}), attendu AAAA ou AAAA-MM")
    else:
        sy = int(m.group(1))
        if sy >= period_end + 1:
            errors.append(f"{w}: link.start {start} n'est pas antérieur à la fin de la période")
        if by and sy < by:
            errors.append(f"{w}: le lien commence ({sy}) avant la naissance ({by})")

    if not isinstance(l.get("origin"), str) or not l["origin"].strip():
        errors.append(f"{w}: link.origin manquant")

    # address
    addr = l.get("address")
    if not isinstance(addr, dict):
        errors.append(f"{w}: link.address manquant (mal imbriqué ?)")
    else:
        for direction in ("owner_to_person", "person_to_owner"):
            a = addr.get(direction)
            if not isinstance(a, dict):
                errors.append(f"{w}: address.{direction} manquant")
                continue
            if not a.get("form"):
                errors.append(f"{w}: address.{direction}.form manquant")
            _check_enum(errors, w, a.get("pronoun"), PRONOUNS, f"address.{direction}.pronoun")

    # --- shared_context -------------------------------------------
    sc = l.get("shared_context") or c.get("shared_context")
    meeting_freq = None
    if not isinstance(sc, dict):
        errors.append(f"{w}: shared_context manquant")
    else:
        if not isinstance(sc.get("summary"), str) or not sc["summary"].strip():
            errors.append(f"{w}: shared_context.summary manquant")
        rec = _check_list(errors, f"{w} shared_context", sc.get("recurring_topics", []),
                          ALL_TOPICS, "recurring_topics", max_len=3)
        sen = _check_list(errors, f"{w} shared_context", sc.get("sensitive_topics", []),
                          ALL_TOPICS, "sensitive_topics", max_len=3)
        common = set(rec) & set(sen)
        if common:
            errors.append(f"{w}: thèmes à la fois récurrents et sensibles : {sorted(common)}")
        meet = sc.get("meeting")
        if not isinstance(meet, dict):
            errors.append(f"{w}: shared_context.meeting manquant")
        else:
            meeting_freq = meet.get("frequency")
            _check_enum(errors, w, meeting_freq, FREQUENCIES, "meeting.frequency")

    # --- communication --------------------------------------------
    comm = l.get("communication") or c.get("communication")
    chan_names = []
    if not isinstance(comm, dict):
        errors.append(f"{w}: communication manquant")
    else:
        chans = comm.get("channels")
        if not isinstance(chans, list) or not chans:
            errors.append(f"{w}: communication.channels doit être une liste non vide")
            chans = []
        for ch in chans:
            if not isinstance(ch, dict):
                errors.append(f"{w}: canal mal formé")
                continue
            _check_enum(errors, w, ch.get("channel"), CHANNELS, "channel")
            _check_enum(errors, w, ch.get("frequency"), FREQUENCIES, "channel.frequency")
            chan_names.append(ch.get("channel"))

        if "NONE" in chan_names and len(chan_names) > 1:
            errors.append(f"{w}: le canal NONE ne peut pas être combiné à d'autres")

        # Règle 6 : Internet plausible
        net = INTERNET_CHANNELS & set(chan_names)
        if net and not ctx["internet_plausible"]:
            errors.append(f"{w}: canaux Internet {sorted(net)} incompatibles avec la machine/l'époque")
        if net and by and (ctx["period_end_year"] - by) > 85:
            warnings.append(f"{w}: canal Internet pour une personne très âgée")

        details = _check_list(errors, f"{w} communication", comm.get("contact_details_needed", []),
                              CONTACT_DETAILS, "contact_details_needed")
        if "EMAIL" in details and not ctx["internet_plausible"]:
            errors.append(f"{w}: contact_details_needed contient EMAIL sans Internet plausible")
        if "LETTER" in chan_names and "POSTAL_ADDRESS" not in details:
            warnings.append(f"{w}: canal LETTER sans POSTAL_ADDRESS")
        if "PHONE" in chan_names and "PHONE" not in details:
            warnings.append(f"{w}: canal PHONE sans PHONE dans contact_details_needed")
        if "EMAIL" in chan_names and "EMAIL" not in details:
            warnings.append(f"{w}: canal EMAIL sans EMAIL dans contact_details_needed")

    # --- computer -------------------------------------------------
    comp = l.get("computer") or c.get("computer")
    importance = None
    if not isinstance(comp, dict):
        errors.append(f"{w}: computer manquant")
    else:
        importance = comp.get("importance")
        _check_enum(errors, w, importance, IMPORTANCES, "computer.importance")

        allowed_docs = set().union(*(DOCUMENT_CATEGORIES[cat] for cat in spec["categories"]))
        docs = _check_list(errors, f"{w} computer", comp.get("document_types", []),
                           allowed_docs, "document_types")
        if importance in DOC_COUNT:
            lo, hi = DOC_COUNT[importance]
            if not lo <= len(docs) <= hi:
                errors.append(f"{w}: {len(docs)} document_types pour importance {importance} "
                              f"(attendu {lo}-{hi})")

        role = comp.get("machine_role")
        if role is None:
            role = "NONE"
            warnings.append(f"{w}: machine_role null (interprété comme NONE)")
        _check_enum(errors, w, role, set(MACHINE_ROLES), "machine_role")
        if importance == "NONE" and role != "NONE":
            errors.append(f"{w}: importance NONE mais machine_role {role}")
        if importance in {"REGULAR", "MAJOR"} and role == "NONE":
            warnings.append(f"{w}: importance {importance} mais machine_role NONE")

    # --- cohérences croisées -------------------------------------
    # Règle 11 : DECEASED
    if status == "DECEASED":
        if chan_names and set(chan_names) != {"NONE"}:
            errors.append(f"{w}: DECEASED, les canaux doivent être uniquement NONE")
        if importance not in (None, "NONE", "RARE"):
            errors.append(f"{w}: DECEASED, importance doit être NONE ou RARE")
        if meeting_freq not in (None, "NEVER"):
            warnings.append(f"{w}: DECEASED mais meeting.frequency = {meeting_freq}")
    elif status in {"BROKEN", "ESTRANGED"} and ("WARM" == l.get("tone")):
        warnings.append(f"{w}: statut {status} avec un ton WARM")

    # Règle 12 : statut cohérent avec l'âge
    if by:
        age = period_end - by
        if age > 100 and status != "DECEASED":
            errors.append(f"{w}: {age} ans en fin de période mais statut {status}")
        elif age > 92 and status not in {"DECEASED"}:
            warnings.append(f"{w}: {age} ans en fin de période, statut {status} peu probable")

    # Règle 13 : proximité vs canaux
    if "VISIT" in chan_names and meeting_freq == "NEVER":
        warnings.append(f"{w}: canal VISIT mais meeting.frequency NEVER")
    if status == "ACTIVE" and cl == 1:
        warnings.append(f"{w}: lien ACTIVE avec closeness 1")


# ------------------------------------------------------------
# Validation du lot complet
# ------------------------------------------------------------
def validate_contacts_response(
    raw,
    link_type: str,
    batch_size: int,
    slots: list,
    owner_birth_year: int,
    period_end_year: int,
    already_created: list | None = None,
    internet_plausible: bool = False,
    owner_last_name: str | None = None,
) -> ValidationResult:
    res = ValidationResult()

    # 1. JSON
    if isinstance(raw, str):
        try:
            data = parse_response(raw)
        except json.JSONDecodeError as e:
            res.errors.append(f"JSON invalide : {e}")
            return res
    else:
        data = raw

    if not isinstance(data, dict) or "contacts" not in data:
        res.errors.append("L'objet racine doit être de la forme {\"contacts\": [...]}")
        return res
    extra = set(data) - {"contacts"}
    if extra:
        res.warnings.append(f"Clés inattendues à la racine : {sorted(extra)}")

    contacts = data["contacts"]
    if not isinstance(contacts, list):
        res.errors.append("'contacts' doit être une liste")
        return res
    res.contacts = contacts

    # 2. Nombre et slot_id
    if len(contacts) != batch_size:
        res.errors.append(f"{len(contacts)} contacts reçus, {batch_size} attendus")

    slot_by_id = {s["slot_id"]: s for s in slots}
    got_ids = [c.get("slot_id") for c in contacts if isinstance(c, dict)]
    missing = set(slot_by_id) - set(got_ids)
    unknown = set(got_ids) - set(slot_by_id)
    dupes = {i for i in got_ids if got_ids.count(i) > 1}
    if missing:
        res.errors.append(f"slot_id manquants : {sorted(missing)}")
    if unknown:
        res.errors.append(f"slot_id inconnus : {sorted(map(str, unknown))}")
    if dupes:
        res.errors.append(f"slot_id en double : {sorted(map(str, dupes))}")

    if link_type not in LINK_REGISTRY:
        res.errors.append(f"Type de lien inconnu : {link_type}")
        return res

    ctx = {
        "spec": LINK_REGISTRY[link_type],
        "link_type": link_type,
        "owner_birth_year": owner_birth_year,
        "owner_last_name": owner_last_name,
        "period_end_year": period_end_year,
        "internet_plausible": internet_plausible,
        "already": {_norm(a if isinstance(a, str) else _full_name(a))
                    for a in (already_created or [])},
    }

    # 3. Chaque contact
    for i, c in enumerate(contacts):
        sid = c.get("slot_id") if isinstance(c, dict) else None
        _validate_contact(c, i, slot_by_id.get(sid), ctx, res.errors, res.warnings)

    # 4. Unicité des noms dans le lot + variété
    names = [_norm(_full_name(c["person"])) for c in contacts
             if isinstance(c, dict) and isinstance(c.get("person"), dict)]
    for n in {n for n in names if n and names.count(n) > 1}:
        res.errors.append(f"Nom en double dans le lot : {n!r}")

    if len(contacts) >= 3:
        tones = [c.get("link", {}).get("tone") for c in contacts if isinstance(c, dict)]
        imps = [(c.get("link", {}).get("computer") or c.get("computer") or {}).get("importance")
                for c in contacts if isinstance(c, dict)]
        if len(set(tones)) == 1:
            res.warnings.append(f"Aucune variété de ton (tous {tones[0]})")
        if len(set(imps)) == 1:
            res.warnings.append(f"Aucune variété d'importance informatique (toutes {imps[0]})")

    return res
    
    
    
#############################################################
## utilisation : 
#############################################################
def generate_batch(call_llm, prompt, max_attempts=3, **val_kwargs):
    feedback = ""
    for attempt in range(1, max_attempts + 1):
        raw = call_llm(prompt + feedback)
        res = validate_contacts_response(raw, **val_kwargs)
        if res.warnings:
            print(res.report())
        if res.ok:
            return res.contacts
        feedback = (
            "\n\n## ERREURS DE LA TENTATIVE PRÉCÉDENTE (à corriger)\n"
            + "\n".join(f"- {e}" for e in res.errors)
        )
    raise RuntimeError(f"Échec après {max_attempts} tentatives :\n{res.report()}")


contacts = generate_batch(
    call_llm, prompt,
    link_type="FRIEND",
    batch_size=3,
    slots=slots,                      # la même liste que pour build_contacts_request
    owner_birth_year=1958,
    period_end_year=2001,
    already_created=["Jean Lambert"],
    internet_plausible=True,          # à calculer depuis tes contraintes machine
    owner_last_name="Martin",
)
    
    
