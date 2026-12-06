
from .base_module import BaseModule, JsonObject
from .description_helper import describe_module


class Birth(BaseModule):

    DEFAULTS = {
        "date": None,
        "place": "",
        "country": ""
    }

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "NAISSANCE",
            self.to_dict(),
            include_empty
        )


class Identity(BaseModule):

    DEFAULTS = {
        "person_id": "",
        "first_name": "",
        "middle_names": [],
        "last_name": "",
        "nickname": "",
        "gender": "",
        "birth": {},
        "nationality": [],
        "marital_status": "",
        "profile_summary": "",
        "occupation_title": ""
    }

    def __init__(self, data=None, **kwargs):
        super().__init__(data, **kwargs)

        birth_data = self.get_value("birth", {})

        if isinstance(birth_data, Birth):
            self.birth = birth_data
        elif isinstance(birth_data, JsonObject):
            self.birth = Birth.from_dict(birth_data.to_dict())
        elif isinstance(birth_data, dict):
            self.birth = Birth.from_dict(birth_data)
        else:
            self.birth = Birth()

    @property
    def full_name(self):
        parts = [
            self.first_name,
            *self.middle_names,
            self.last_name
        ]

        return " ".join(
            part for part in parts if part
        )

    def to_dict(self):
        data = super().to_dict()
        data["birth"] = self.birth.to_dict()
        return data

    def get_description(self, language="fr", include_empty=False):
        return describe_module(
            "IDENTITÉ PERSONNELLE",
            self.to_dict(),
            include_empty
        )
