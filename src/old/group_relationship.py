
from dataclasses import dataclass
from typing import Optional


@dataclass
class GroupRelationship:
    """
    Représente une relation entre deux personnages RETROLIFE.

    Les deux personnes sont identifiées par leur person_id.
    """

    # Identification
    relationship_id: str = ""

    person_id: str = ""
    related_person_id: str = ""

    # Nature de la relation
    relationship_type: str = ""
    relationship_subtype: str = ""

    description: str = ""

    # Temporalité
    start_date: Optional[str] = None
    end_date: Optional[str] = None

    is_active: bool = True

    # Qualité de la relation
    closeness: Optional[int] = None
    relationship_quality: str = ""

    frequency_of_contact: str = ""

    # Informations complémentaires
    context: str = ""
    notes: str = ""

    # Métadonnées
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    # --------------------------------------------------------
    # JSON EXPORT
    # --------------------------------------------------------

    def to_dict(self):

        return {
            "relationship_id": self.relationship_id,
            "person_id": self.person_id,
            "related_person_id": self.related_person_id,

            "relationship_type": self.relationship_type,
            "relationship_subtype": self.relationship_subtype,
            "description": self.description,

            "start_date": self.start_date,
            "end_date": self.end_date,
            "is_active": self.is_active,

            "closeness": self.closeness,
            "relationship_quality": self.relationship_quality,
            "frequency_of_contact": self.frequency_of_contact,

            "context": self.context,
            "notes": self.notes,

            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    # --------------------------------------------------------
    # JSON IMPORT
    # --------------------------------------------------------

    @classmethod
    def from_dict(cls, data):

        return cls(
            relationship_id=data.get("relationship_id", ""),

            person_id=data.get("person_id", ""),
            related_person_id=data.get("related_person_id", ""),

            relationship_type=data.get("relationship_type", ""),
            relationship_subtype=data.get("relationship_subtype", ""),
            description=data.get("description", ""),

            start_date=data.get("start_date"),
            end_date=data.get("end_date"),
            is_active=data.get("is_active", True),

            closeness=data.get("closeness"),
            relationship_quality=data.get("relationship_quality", ""),
            frequency_of_contact=data.get("frequency_of_contact", ""),

            context=data.get("context", ""),
            notes=data.get("notes", ""),

            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )
