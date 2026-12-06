
from .base_module import BaseModule
from .description_helper import describe_module

class Personality(BaseModule):

    DEFAULTS = {
        "character": "",
        "temperament": "",
        "positive_traits": [],
        "negative_traits": [],
        "strengths": [],
        "weaknesses": [],
        "fears": [],
        "ambitions": [],
        "values": [],
        "social_behavior": "",
        "habits": [],
        "daily_routine": ""
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "PERSONNALITÉ ET CARACTÈRE",
            self.to_dict(),
            include_empty
        )