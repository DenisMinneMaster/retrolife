from dataclasses import dataclass, field
from typing import Dict, Optional

from person_life import PersonLife


@dataclass
class PersonRegistry:
    """
    Référentiel central des personnes d'un univers RETROLIFE.

    Chaque personne est enregistrée une seule fois.
    """

    persons: Dict[str, PersonLife] = field(
        default_factory=dict
    )

    def add_person(self, person: PersonLife):
        person_id = person.person_id

        if not person_id:
            raise ValueError("La personne doit posséder un person_id.")

        if person_id in self.persons:
            raise ValueError(
                f"Personne déjà enregistrée : {person_id}"
            )

        self.persons[person_id] = person

    def get_person(self, person_id: str) -> Optional[PersonLife]:
        return self.persons.get(person_id)

    def remove_person(self, person_id: str):
        return self.persons.pop(person_id, None)

    def get_all_persons(self):
        return list(self.persons.values())

    def to_dict(self):
        return {
            person_id: person.to_dict()
            for person_id, person in self.persons.items()
        }

    @classmethod
    def from_dict(cls, data):
        registry = cls()

        for person_id, person_data in data.items():
            person = PersonLife.from_dict(person_data)
            registry.add_person(person)

        return registry
