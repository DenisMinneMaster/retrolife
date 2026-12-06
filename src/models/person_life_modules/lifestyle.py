
from .base_module import BaseModule
from .description_helper import describe_module

class Lifestyle(BaseModule):

    DEFAULTS = {
        "daily_routine": [],
        "weekly_routine": [],
        "food_preferences": [],
        "smoking": "",
        "alcohol_consumption": "",
        "sports": [],
        "transportation": "",
        "shopping_habits": [],
        "household_habits": []
    }


    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "MODE DE VIE ET HABITUDES QUOTIDIENNES",
            self.to_dict(),
            include_empty
        )

