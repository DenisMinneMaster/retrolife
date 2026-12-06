
from .base_module import BaseModule
from .description_helper import describe_module

class PersonalityConstraints(BaseModule):

    DEFAULTS = {
        "fixed_facts": [],
        "inferred_facts": [],
        "invented_facts": [],
        "unknown_facts": [],
        "contradictions": []
    }

    def get_description(self, language="fr", include_empty=False):

        data = self.to_dict()

        sections = [
            ("FAITS ÉTABLIS", "fixed_facts"),
            ("INFORMATIONS DÉDUITES", "inferred_facts"),
            ("INFORMATIONS INVENTÉES", "invented_facts"),
            ("INFORMATIONS INCONNUES", "unknown_facts"),
            ("CONTRADICTIONS IDENTIFIÉES", "contradictions")
        ]

        descriptions = []

        for title, key in sections:

            values = data.get(key, [])

            if not values and not include_empty:
                continue

            description = describe_module(
                title,
                {"informations": values},
                include_empty
            )

            if description:
                descriptions.append(description)

        if not descriptions:
            return ""

        return "FIABILITÉ DES INFORMATIONS\n" + "\n\n".join(descriptions)

