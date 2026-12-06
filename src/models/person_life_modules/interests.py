
from .base_module import BaseModule
from .description_helper import describe_module

class Interests(BaseModule):

    DEFAULTS = {
        "hobbies": [],
        "sports": [],
        "music": [],
        "movies": [],
        "books": [],
        "television": [],
        "games": [],
        "technology": [],
        "other_interests": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "CENTRES D'INTÉRÊT ET LOISIRS",
            self.to_dict(),
            include_empty
        )

