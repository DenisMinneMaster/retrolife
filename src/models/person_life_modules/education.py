
from .base_module import BaseModule
from .description_helper import describe_module

class Education(BaseModule):

    DEFAULTS = {
        "education_level": "",
        "schools": [],
        "training": [],
        "skills": []
    }


    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "ÉDUCATION ET FORMATION",
            self.to_dict(),
            include_empty
        )

