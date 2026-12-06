
from .base_module import BaseModule
from .description_helper import describe_module

class Physical(BaseModule):

    DEFAULTS = {
        "sex": "",
        "height_cm": None,
        "weight_kg": None,
        "body_type": "",
        "hair": {
            "color": "",
            "style": "",
            "description": ""
        },
        "eyes": {
            "color": ""
        },
        "skin": "",
        "distinctive_features": [],
        "clothing_style": ""
    }


    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "APPARENCE PHYSIQUE",
            self.to_dict(),
            include_empty
        )



