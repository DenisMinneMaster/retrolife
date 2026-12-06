
from __future__ import annotations
import json
from pathlib import Path
from relationship import Relationship
from person_life import PersonLife
from typing import TYPE_CHECKING
import os

if TYPE_CHECKING:
    from app_project import AppProject

class RelationshipManager:
    """
    Gestionnaire central des personnes et des relations.

    Les personnes sont conservées en mémoire mais ne sont pas
    sauvegardées par cette classe.

    Seules les relations sont enregistrées dans le fichier JSON.
    """

    def __init__(self, app_project : AppProject, relationship: Relationship):
        self._relationship = relationship
        self._app_project = app_project
        self._persons: list[PersonLife] = []
        self._relations: list[Relationship] = []
        self._filename: str = ""
        self.main_person_id = ""

    # ==================================================
    # PERSONNES
    # ==================================================

    def add_person(self, person: PersonLife) -> None:
        """Ajoute une personne."""

        if not isinstance(person, PersonLife):
            raise TypeError("Un objet PersonLife est attendu.")

        if self.get_person(person.person_id) is not None:
            raise ValueError(
                f"La personne {person.person_id} existe déjà."
            )

        self._persons.append(person)

    def remove_person(self, person_id: str) -> bool:
        """
        Supprime une personne.

        Refuse la suppression si une relation utilise son identifiant.
        """

        person = self.get_person(person_id)

        if person is None:
            return False

        if any(
            relation.from_id == person_id
            or relation.to_id == person_id
            for relation in self._relations
        ):
            raise ValueError(
                f"La personne {person_id} est encore liée à une relation."
            )

        self._persons.remove(person)
        return True

    def get_person(self, person_id: str) -> PersonLife | None:
        """Recherche une personne par son identifiant."""

        return next(
            (
                person for person in self._persons
                if person.person_id == person_id
            ),
            None
        )

    def load_person(self, person_id: str) -> bool:
        """
        Charge une personne.

        La construction de l'objet est confiée à PersonLife.
        """
        filename = os.path.join(self._app_project.get_story_folder(), f"{person_id}.json")
        try:
            new_person = PersonLife.loadfile(filename)
        except (FileNotFoundError, ValueError):
            return False
        self.add_person(new_person)
        return True  



    # ==================================================
    # RELATIONS
    # ==================================================

    def add_relation(self, relation: Relationship) -> None:
        """Ajoute une relation."""

        if not isinstance(relation, Relationship):
            raise TypeError("Un objet Relationship est attendu.")

        if self.get_relation(relation.id) is not None:
            raise ValueError(
                f"La relation {relation.id} existe déjà."
            )

        # Vérification du type
        if not self._relationship.is_valid_type(relation.type):
            raise ValueError(
                f"Type de relation invalide : {relation.type}"
            )

        # Vérification des personnes associées
        if self.get_person(relation.from_id) is None:
            raise ValueError(
                f"Personne source introuvable : {relation.from_id}"
            )

        if self.get_person(relation.to_id) is None:
            raise ValueError(
                f"Personne cible introuvable : {relation.to_id}"
            )

        self._relations.append(relation)

    def remove_relation(self, relation_id: str) -> bool:
        """Supprime une relation."""

        relation = self.get_relation(relation_id)

        if relation is None:
            return False

        self._relations.remove(relation)
        return True

    def get_relation(self, relation_id: str) -> Relationship | None:
        """Recherche une relation par son identifiant."""

        return next(
            (
                relation for relation in self._relations
                if relation.id == relation_id
            ),
            None
        )

    # ==================================================
    # ASSOCIATION PERSONNES / RELATIONS
    # ==================================================

    def get_related_persons(
        self,
        relation_id: str
    ) -> tuple[PersonLife, PersonLife] | None:
        """
        Retourne les deux personnes associées à une relation.
        """

        relation = self.get_relation(relation_id)

        if relation is None:
            return None

        person_from = self.get_person(relation.from_id)
        person_to = self.get_person(relation.to_id)

        if person_from is None or person_to is None:
            raise ValueError(
                f"Association incomplète pour la relation {relation_id}."
            )

        return person_from, person_to

    def get_person_relations(self, person_id: str) -> list[Relationship]:
        """Retourne toutes les relations d'une personne."""

        if self.get_person(person_id) is None:
            raise ValueError(f"Personne inconnue : {person_id}")

        return [
            relation
            for relation in self._relations
            if person_id in (relation.from_id, relation.to_id)
        ]

    # ==================================================
    # SAUVEGARDE/CHARGEMENT
    # ==================================================

    def save_file(self, filename: str | None = None) -> None:
        """
        Sauvegarde uniquement les relations.

        Les personnes ne sont jamais sauvegardées ici.
        """
        if(filename == None):
            filename = self._filename

        data = {
            "main_person_id": self.main_person_id,
            "relations": [
                relation.to_dict()
                for relation in self._relations
            ],
            "persons": [
                person.person_id
                for person in self._persons
            ]
        }

        with Path(filename).open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=2
            )

    def load_file(self, filename: str) -> bool:
        """
        Charge les personnes et les relations depuis un fichier JSON.

        Les objets Relationship sont construits et validés
        avant de remplacer la collection actuelle.
        """
        self._filename = filename

        with Path(filename).open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError(
                "Le fichier des relations doit contenir un objet JSON."
            )

        self.main_person_id = data.get("main_person_id", "")

        # Repartir d'un état propre pour éviter les doublons
        # si load_file est appelé plusieurs fois.
        self._relations.clear()
        self._persons.clear()

        for person_id in data.get("persons", []):
            if not self.load_person(person_id):
                self._app_project.write("load failed : " + str(person_id))
                return False

        relations = [
            Relationship.from_dict(item)
            for item in data.get("relations", [])
        ]

        ids = [relation.id for relation in relations]

        if len(ids) != len(set(ids)):
            raise ValueError(
                "Le fichier contient des identifiants de relations en double."
            )

        for relation in relations:
            if self.get_person(relation.from_id) is None:
                raise ValueError(
                    f"Personne source introuvable : {relation.from_id}"
                )

            if self.get_person(relation.to_id) is None:
                raise ValueError(
                    f"Personne cible introuvable : {relation.to_id}"
                )

        self._relations = relations
        return True
    # ==================================================
    # ACCES AUX COLLECTIONS
    # ==================================================

    @property
    def persons(self) -> tuple[PersonLife, ...]:
        return tuple(self._persons)

    @property
    def relations(self) -> tuple[Relationship, ...]:
        return tuple(self._relations)

    @property
    def main_person_id(self) -> str:
        return self._main_person_id

    @main_person_id.setter
    def main_person_id(self, value: str) -> None:
        self._main_person_id = value

    def count_persons(self) -> int:
        return len(self._persons)

    def count_relations(self) -> int:
        return len(self._relations)

    def clear_relations(self) -> None:
        self._relations.clear()

    def clear_persons(self) -> None:
        if self._relations:
            raise ValueError(
                "Impossible de vider les personnes tant que "
                "des relations existent."
            )

        self._persons.clear()
