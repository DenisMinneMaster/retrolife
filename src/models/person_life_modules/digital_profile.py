
from .base_module import BaseModule
from .description_helper import describe_module

class DigitalProfile(BaseModule):

    DEFAULTS = {
        "computer_owner": None,
        "computer_usage": [],
        "computer_skill_level": "",
        "typing_skill": "",
        "internet_usage": "",
        "email_usage": "",
        "favorite_applications": [],
        "file_organization": "",
        "computer_habits": [],
        "typical_documents": [],
        "digital_personality": "",
        "privacy_habits": ""
    }


    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "PROFIL NUMÉRIQUE ET INFORMATIQUE",
            self.to_dict(),
            include_empty
        )

