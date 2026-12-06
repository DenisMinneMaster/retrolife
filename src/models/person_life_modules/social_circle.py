
from .base_module import BaseModule
from .description_helper import describe_module

class SocialCircle(BaseModule):

    DEFAULTS = {
        "friends": [],
        "colleagues": [],
        "neighbors": [],
        "acquaintances": [],
        "social_habits": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "CERCLE SOCIAL ET RELATIONS",
            self.to_dict(),
            include_empty
        )

