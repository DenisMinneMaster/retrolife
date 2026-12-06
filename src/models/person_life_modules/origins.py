
from .base_module import BaseModule
from .description_helper import describe_module

class Origins(BaseModule):

    DEFAULTS = {
        "birthplace": "",
        "birth_country": "",
        "family_background": "",
        "social_background": "",
        "childhood": "",
        "parents": {
            "father_id": None,
            "mother_id": None
        },
        "siblings": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "ORIGINES ET ENFANCE",
            self.to_dict(),
            include_empty
        )
