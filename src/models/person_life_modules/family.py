
from .base_module import BaseModule
from .description_helper import describe_module

class Family(BaseModule):

    DEFAULTS = {
        "spouse_id": None,
        "children": [],
        "family_relationships": "",
        "family_habits": [],
        "important_family_dates": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "VIE FAMILIALE",
            self.to_dict(),
            include_empty
        )

