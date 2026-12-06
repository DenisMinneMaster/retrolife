
from .base_module import BaseModule
from .description_helper import describe_module

class Travel(BaseModule):

    DEFAULTS = {
        "travel_habits": "",
        "favorite_destinations": [],
        "past_trips": [],
        "planned_trips": [],
        "travel_companions": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "VOYAGES ET DÉPLACEMENTS",
            self.to_dict(),
            include_empty
        )

