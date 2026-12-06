
from .base_module import BaseModule
from .description_helper import describe_module

class Health(BaseModule):

    DEFAULTS = {
        "general_condition": "",
        "medical_history": [],
        "chronic_conditions": [],
        "allergies": [],
        "medications": [],
        "medical_contacts": [],
        "vaccinations": [],
        "medical_habits": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "SANTÉ ET HISTORIQUE MÉDICAL",
            self.to_dict(),
            include_empty
        )

