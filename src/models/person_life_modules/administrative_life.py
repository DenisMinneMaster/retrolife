
from .base_module import BaseModule
from .description_helper import describe_module

class AdministrativeLife(BaseModule):

    DEFAULTS = {
        "bank": [],
        "insurance": [],
        "telephone_provider": None,
        "internet_provider": None,
        "subscriptions": [],
        "vehicles": [],
        "official_documents": [],
        "administrative_contacts": []
    }


    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "VIE ADMINISTRATIVE",
            self.to_dict(),
            include_empty
        )

