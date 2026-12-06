
from .base_module import BaseModule
from .description_helper import describe_module

class Residence(BaseModule):

    DEFAULTS = {
        "current_address": {
            "street": "",
            "number": "",
            "postal_code": "",
            "city": "",
            "region": "",
            "country": ""
        },
        "housing_type": "",
        "ownership": "",
        "description": "",
        "household_members": [],
        "rooms": [],
        "neighborhood": "",
        "previous_residences": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "LOGEMENT ET LIEUX DE VIE",
            self.to_dict(),
            include_empty
        )

