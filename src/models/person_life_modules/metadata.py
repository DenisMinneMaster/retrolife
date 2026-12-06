
from .base_module import BaseModule
from .description_helper import describe_module


class Metadata(BaseModule):

    DEFAULTS = {
        "project_id": "",
        "schema_version": "1.0",
        "generation_date": "",
        "source_file": "",
        "language": "fr-BE",
        "country": "BE",
        "generation_status": "draft"
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "INFORMATIONS SUR LE DOSSIER",
            self.to_dict(),
            include_empty
        )

