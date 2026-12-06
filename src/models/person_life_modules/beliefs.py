
from .base_module import BaseModule
from .description_helper import describe_module

class Beliefs(BaseModule):

    DEFAULTS = {
        "religion": "",
        "religious_practice": "",
        "political_orientation": "Unknown",
        "personal_values": [],
        "worldview": ""
    }


    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "CONVICTIONS ET CROYANCES",
            self.to_dict(),
            include_empty
        )

