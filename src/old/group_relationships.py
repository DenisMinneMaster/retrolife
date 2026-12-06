
import json

from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional

from .group_relationship import GroupRelationship


@dataclass
class GroupRelationships:
    """
    Gestionnaire central des relations RETROLIFE.
    """

    relationships: List[GroupRelationship] = field(
        default_factory=list
    )

    # ========================================================
    # ADD
    # ========================================================

    def add(self, relationship: GroupRelationship):

        if not relationship.relationship_id:
            raise ValueError(
                "relationship_id est obligatoire."
            )

        if any(
            item.relationship_id == relationship.relationship_id
            for item in self.relationships
        ):
            raise ValueError(
                f"Identifiant déjà utilisé : {relationship.relationship_id}"
            )

        if not relationship.person_id or not relationship.related_person_id:
            raise ValueError(
                "Les deux identifiants de personnes sont obligatoires."
            )

        if relationship.person_id == relationship.related_person_id:
            raise ValueError(
                "Une personne ne peut pas être liée à elle-même."
            )

        self.relationships.append(relationship)

    # ========================================================
    # GET
    # ========================================================

    def get(self, relationship_id: str) -> Optional[GroupRelationship]:

        return next(
            (
                item for item in self.relationships
                if item.relationship_id == relationship_id
            ),
            None
        )

    def get_all(self):

        return self.relationships

    def get_for_person(self, person_id):

        return [
            item for item in self.relationships
            if item.person_id == person_id
        ]

    def get_all_for_person(self, person_id):

        return [
            item for item in self.relationships
            if (
                item.person_id == person_id
                or item.related_person_id == person_id
            )
        ]

    def get_between(self, person_id: str, related_person_id: str):

        return [
            item for item in self.relationships
            if (
                item.person_id == person_id
                and item.related_person_id == related_person_id
            )
            or (
                item.person_id == related_person_id
                and item.related_person_id == person_id
            )
        ]

    def get_active_for_person(self, person_id: str):

        return [
            item for item in self.get_for_person(person_id)
            if item.is_active
        ]

    # ========================================================
    # UPDATE
    # ========================================================

    def update(self, relationship_id: str, **kwargs):

        relationship = self.get(relationship_id)

        if relationship is None:
            raise ValueError(
                f"Relation introuvable : {relationship_id}"
            )

        allowed_fields = {
            "relationship_type",
            "relationship_subtype",
            "description",
            "start_date",
            "end_date",
            "is_active",
            "closeness",
            "relationship_quality",
            "frequency_of_contact",
            "context",
            "notes",
            "updated_at"
        }

        for key, value in kwargs.items():

            if key not in allowed_fields:
                raise ValueError(
                    f"Champ non modifiable : {key}"
                )

            setattr(relationship, key, value)

        return relationship

    # ========================================================
    # REMOVE
    # ========================================================

    def remove(self, relationship_id: str):

        self.relationships = [
            item for item in self.relationships
            if item.relationship_id != relationship_id
        ]

    # ========================================================
    # JSON EXPORT
    # ========================================================

    def to_dict(self):

        return {
            "relationships": [
                item.to_dict()
                for item in self.relationships
            ]
        }

    # ========================================================
    # JSON IMPORT
    # ========================================================

    @classmethod
    def from_dict(cls, data):

        return cls(
            relationships=[
                GroupRelationship.from_dict(item)
                for item in data.get("relationships", [])
            ]
        )

    # ========================================================
    # SAVE FILE
    # ========================================================

    def save_file(self, filename, indent=2):

        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:

            json.dump(
                self.to_dict(),
                file,
                indent=indent,
                ensure_ascii=False
            )

        return True

    # ========================================================
    # LOAD FILE
    # ========================================================

    @classmethod
    def load_file(cls, filename):

        path = Path(filename)

        if not path.exists():
            raise FileNotFoundError(
                f"Fichier de relations introuvable : {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Le chemin indiqué n'est pas un fichier : {path}"
            )

        try:

            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)

        except json.JSONDecodeError as error:

            raise ValueError(
                f"Fichier JSON invalide : {error}"
            ) from error

        return cls.from_dict(data)

    # ========================================================
    # VALIDATION
    # ========================================================

    def validate(self):

        errors = []
        ids = set()

        for relationship in self.relationships:

            if not relationship.relationship_id:
                errors.append("Une relation ne possède pas d'identifiant.")

            elif relationship.relationship_id in ids:
                errors.append(
                    f"Identifiant dupliqué : {relationship.relationship_id}"
                )

            ids.add(relationship.relationship_id)

            if not relationship.person_id:
                errors.append(
                    f"{relationship.relationship_id} : person_id manquant."
                )

            if not relationship.related_person_id:
                errors.append(
                    f"{relationship.relationship_id} : related_person_id manquant."
                )

            if relationship.person_id == relationship.related_person_id:
                errors.append(
                    f"{relationship.relationship_id} : relation avec soi-même."
                )

            if relationship.closeness is not None:
                if not 1 <= relationship.closeness <= 10:
                    errors.append(
                        f"{relationship.relationship_id} : "
                        "closeness doit être compris entre 1 et 10."
                    )

        return errors
