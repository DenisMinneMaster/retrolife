
from .base_module import BaseModule
from .description_helper import describe_module

class Relationships(BaseModule):

    DEFAULTS = {
        "romantic_history": [],
        "current_relationship": None,
        "relationship_quality": "",
        "previous_relationships": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "RELATIONS SENTIMENTALES",
            self.to_dict(),
            include_empty
        )

