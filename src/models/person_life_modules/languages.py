from .base_module import BaseModule
from .description_helper import describe_module

class Languages(BaseModule):

    DEFAULTS = {
        "native_language": "",
        "spoken_languages": []
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "LANGUES ET COMMUNICATION",
            self.to_dict(),
            include_empty
        )

