from copy import deepcopy


class Relationship:
    """
    Représente une relation entre deux personnes.

    Une instance = une relation.

    Les données sont fournies sous forme de dictionnaire Python
    et peuvent être récupérées avec to_dict().

    type_relations : dictionnaire de catégories, chacune associant
    un type de relation à son type réciproque, par exemple :
        {"famille": {"parent": "enfant", "enfant": "parent"}}
    """

    SCHEMA_VERSION = 1

    STATUSES = {
        "ACTIVE", "DISTANT", "ESTRANGED", "BROKEN", "DECEASED"
    }

    TONES = {
        "WARM", "AFFECTIONATE", "FORMAL", "RESPECTFUL",
        "COLD", "TENSE", "CONFLICTUAL", "DEPENDENT"
    }

    CHANNELS = {
        "VISIT", "LETTER", "GREETING_CARD", "PHONE",
        "EMAIL", "INSTANT_MESSAGING", "FORUM", "NONE"
    }

    FREQUENCIES = {
        "DAILY", "WEEKLY", "MONTHLY", "QUARTERLY",
        "YEARLY", "RARE", "NEVER"
    }

    IMPORTANCES = {
        "NONE", "RARE", "REGULAR", "MAJOR"
    }

    SHEET_LEVELS = {"SEED", "SIMPLE", "COMPLEX"}
    SHEET_STATUSES = {"TODO", "DONE", "LOCKED"}

    # CORRECTION : le paramètre `data` manquait dans la signature
    def __init__(self, data: dict, type_relations: dict):
        if not isinstance(data, dict):
            raise TypeError("Relationship attend un dictionnaire.")

        self._data = deepcopy(data)
        self._type_relations = type_relations
        self.validate()

    # ---------------------------------------------------------
    # VALIDATION
    # ---------------------------------------------------------

    @staticmethod
    def _check_enum(value, allowed, field):
        if value not in allowed:
            raise ValueError(
                f"Valeur invalide pour {field}: {value}. "
                f"Valeurs autorisées: {sorted(allowed)}"
            )

    def validate(self):
        d = self._data

        if d.get("schema_version") != self.SCHEMA_VERSION:
            raise ValueError("Version de schéma non supportée.")

        if not isinstance(d.get("owner_id"), str):
            raise ValueError("owner_id doit être une chaîne.")

        persons = d.get("persons")
        if not isinstance(persons, dict):
            raise ValueError("persons doit être un dictionnaire.")

        links = d.get("links")
        if not isinstance(links, list):
            raise ValueError("links doit être une liste.")

        if len(links) != 1:
            raise ValueError(
                "Une instance Relationship doit contenir exactement "
                "une relation dans links."
            )

        for person_id, person in persons.items():
            if not isinstance(person, dict):
                raise ValueError(f"Personne invalide : {person_id}")

            self._check_enum(
                person.get("sheet_level"),
                self.SHEET_LEVELS,
                "sheet_level"
            )
            self._check_enum(
                person.get("sheet_status"),
                self.SHEET_STATUSES,
                "sheet_status"
            )

        link = links[0]

        # CORRECTION : on vérifie que link est bien un dictionnaire
        if not isinstance(link, dict):
            raise ValueError("links[0] doit être un dictionnaire.")

        for field in ("id", "from", "to", "type"):
            if not isinstance(link.get(field), str):
                raise ValueError(f"Champ links[0].{field} invalide.")

        if link["from"] not in persons and link["from"] != d["owner_id"]:
            raise ValueError("Personne source inconnue.")

        if link["to"] not in persons and link["to"] != d["owner_id"]:
            raise ValueError("Personne cible inconnue.")

        self._check_enum(link.get("status"), self.STATUSES, "status")
        self._check_enum(link.get("tone"), self.TONES, "tone")

        closeness = link.get("closeness")
        if type(closeness) is not int or not 1 <= closeness <= 5:
            raise ValueError("closeness doit être un entier entre 1 et 5.")

        self._check_enum(
            link.get("computer", {}).get("importance"),
            self.IMPORTANCES,
            "computer.importance"
        )

        for channel in link.get("communication", {}).get("channels", []):
            self._check_enum(
                channel.get("channel"),
                self.CHANNELS,
                "communication.channels.channel"
            )
            self._check_enum(
                channel.get("frequency"),
                self.FREQUENCIES,
                "communication.channels.frequency"
            )

        # Validation du type
        # CORRECTION : self.type n'existait pas (propriété ajoutée plus bas)
        if not self.is_valid_type(link["type"]):
            raise ValueError(
                f"Type de relation invalide : {link['type']}"
            )

        return True

    # ---------------------------------------------------------
    # CHARGEMENT DEPUIS IA
    # ---------------------------------------------------------

    @classmethod
    def from_slot(cls, slot: dict, owner_id: str, type_relations: dict):
        """
        Construit une instance Relationship à partir d'un slot externe.

        Args:
            slot: dictionnaire contenant slot_id, person et link.
            owner_id: identifiant de la personne propriétaire.
            type_relations: dictionnaire des types de relations.

        Returns:
            Relationship: instance construite et validée.
        """

        if not isinstance(slot, dict):
            raise TypeError("slot doit être un dictionnaire.")

        if not isinstance(owner_id, str):
            raise TypeError("owner_id doit être une chaîne.")

        person_data = deepcopy(slot.get("person", {}))
        link_data = deepcopy(slot.get("link", {}))

        if not person_data or not link_data:
            raise ValueError("Le slot doit contenir person et link.")

        slot_id = slot.get("slot_id")

        if not isinstance(slot_id, str):
            raise ValueError("slot_id doit être une chaîne.")

        # Identifiant de la personne associée.
        # Dans ce format, on utilise le slot_id comme identifiant provisoire.
        person_id = slot_id

        # Construction de la personne
        person = {
            "name_hint": person_data.get("name_hint"),
            "sex": person_data.get("sex"),
            "birth_year": person_data.get("birth_year"),
            "residence_hint": person_data.get("residence_hint"),
            "description": person_data.get("description"),

            # Valeurs par défaut attendues par Relationship
            "sheet_level": "SIMPLE",
            "sheet_status": "TODO"
        }

        # Conversion du lien
        link = {
            "id": slot_id,

            "from": owner_id,
            "to": person_id,

            "type": link_data.get("type"),

            "status": link_data.get("status"),
            "tone": link_data.get("tone"),
            "closeness": link_data.get("closeness"),

            "start": link_data.get("start"),
            "end": link_data.get("end"),

            "origin": link_data.get("origin"),
            "locked": False,

            "qualifiers": deepcopy(
                link_data.get("qualifiers", [])
            ),

            "address": deepcopy(
                link_data.get("address", {})
            ),

            "shared_context": deepcopy(
                link_data.get("shared_context", {})
            ),

            "communication": deepcopy(
                link_data.get("communication", {})
            ),

            "computer": deepcopy(
                link_data.get("computer", {})
            ),

            "history": []
        }

        # Construction de la structure interne
        data = {
            "schema_version": cls.SCHEMA_VERSION,
            "owner_id": owner_id,

            "persons": {
                person_id: person
            },

            "links": [link]
        }

        return cls(
            data=data,
            type_relations=type_relations
        )

    # ---------------------------------------------------------
    # ACCÈS AUX DONNÉES
    # ---------------------------------------------------------

    @property
    def data(self):
        """Retourne une copie complète des données."""
        return deepcopy(self._data)

    @property
    def owner_id(self):
        return self._data["owner_id"]

    @property
    def persons(self):
        return deepcopy(self._data["persons"])

    @property
    def link(self):
        return deepcopy(self._data["links"][0])

    @property
    def person_id(self):
        return self.link["to"]

    @property
    def link_id(self):
        return self.link["id"]

    # ---------------------------------------------------------
    # ACCÈS AUX PROPRIÉTÉS DE LA RELATION
    # ---------------------------------------------------------

    def _get(self, field):
        return self._data["links"][0].get(field)

    def _set(self, field, value):
        link = self._data["links"][0]
        existed = field in link
        old_value = link.get(field)
        link[field] = value

        try:
            self.validate()
        except Exception:
            # CORRECTION : on restaure aussi l'absence de la clé
            if existed:
                link[field] = old_value
            else:
                del link[field]
            raise

    # CORRECTION : propriété `type` ajoutée (utilisée par la validation)
    @property
    def type(self):
        return self._get("type")

    @type.setter
    def type(self, value):
        self._set("type", value)

    @property
    def status(self):
        return self._get("status")

    @status.setter
    def status(self, value):
        self._check_enum(value, self.STATUSES, "status")
        self._set("status", value)

    @property
    def tone(self):
        return self._get("tone")

    @tone.setter
    def tone(self, value):
        self._check_enum(value, self.TONES, "tone")
        self._set("tone", value)

    @property
    def closeness(self):
        return self._get("closeness")

    @closeness.setter
    def closeness(self, value):
        if type(value) is not int or not 1 <= value <= 5:
            raise ValueError("closeness doit être compris entre 1 et 5.")
        self._set("closeness", value)

    @property
    def start(self):
        return self._get("start")

    @start.setter
    def start(self, value):
        self._set("start", value)

    @property
    def end(self):
        return self._get("end")

    @end.setter
    def end(self, value):
        self._set("end", value)

    @property
    def origin(self):
        return self._get("origin")

    @origin.setter
    def origin(self, value):
        self._set("origin", value)

    @property
    def locked(self):
        return self._get("locked")

    @locked.setter
    def locked(self, value):
        if not isinstance(value, bool):
            raise TypeError("locked doit être un booléen.")
        self._set("locked", value)

    # ---------------------------------------------------------
    # ACCÈS AUX PERSONNES
    # ---------------------------------------------------------

    def get_person(self, person_id):
        return deepcopy(self._data["persons"].get(person_id))

    def update_person(self, person_id, **kwargs):
        if person_id not in self._data["persons"]:
            raise KeyError(f"Personne inconnue : {person_id}")

        person = self._data["persons"][person_id]
        old = deepcopy(person)

        person.update(kwargs)

        try:
            self.validate()
        except Exception:
            self._data["persons"][person_id] = old
            raise

    # ---------------------------------------------------------
    # GESTION DES QUALIFICATIFS
    # ---------------------------------------------------------

    @property
    def qualifiers(self):
        return deepcopy(self._get("qualifiers"))

    def add_qualifier(self, qualifier):
        # CORRECTION : setdefault évite un crash si la clé est absente
        qualifiers = self._data["links"][0].setdefault("qualifiers", [])
        if qualifier not in qualifiers:
            qualifiers.append(qualifier)

    def remove_qualifier(self, qualifier):
        qualifiers = self._data["links"][0].setdefault("qualifiers", [])
        if qualifier in qualifiers:
            qualifiers.remove(qualifier)

    # ---------------------------------------------------------
    # HISTORIQUE
    # ---------------------------------------------------------

    @property
    def history(self):
        return deepcopy(self._get("history"))

    def add_history(self, date, status, reason=None):
        self._check_enum(status, self.STATUSES, "history.status")

        entry = {
            "date": date,
            "status": status,
            "reason": reason
        }

        self._data["links"][0].setdefault("history", []).append(entry)

    # ---------------------------------------------------------
    # CONTEXTE PARTAGÉ
    # ---------------------------------------------------------

    @property
    def shared_context(self):
        return deepcopy(self._get("shared_context"))

    def update_shared_context(self, **kwargs):
        self._data["links"][0].setdefault("shared_context", {}).update(kwargs)

    # ---------------------------------------------------------
    # COMMUNICATION
    # ---------------------------------------------------------

    @property
    def communication(self):
        return deepcopy(self._get("communication"))

    def add_channel(self, channel, frequency):
        self._check_enum(channel, self.CHANNELS, "channel")
        self._check_enum(frequency, self.FREQUENCIES, "frequency")

        communication = self._data["links"][0].setdefault("communication", {})
        channels = communication.setdefault("channels", [])

        channels.append({
            "channel": channel,
            "frequency": frequency
        })

    # ---------------------------------------------------------
    # SAUVEGARDE
    # ---------------------------------------------------------

    def to_dict(self):
        """
        Retourne un dictionnaire indépendant, prêt pour json.dump().
        """
        self.validate()
        return deepcopy(self._data)

    def __repr__(self):
        return (
            f"Relationship("
            f"id={self.link_id!r}, "
            f"owner={self.owner_id!r}, "
            f"person={self.person_id!r}, "
            f"status={self.status!r})"
        )

    # ---------------------------------------------------------
    # RELATION
    # ---------------------------------------------------------

    # CORRECTION : le paramètre s'appelait type_relations mais le corps
    # utilisait relation_type (NameError) ; noms harmonisés.
    def is_valid_type(self, relation_type: str) -> bool:
        return any(
            relation_type in relations
            for relations in self._type_relations.values()
        )

    def get_reciprocal(self, relation_type: str) -> str:
        for relations in self._type_relations.values():
            if relation_type in relations:
                return relations[relation_type]

        raise ValueError(
            f"Type de relation inconnu : {relation_type}"
        )
