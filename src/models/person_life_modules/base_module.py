
from copy import deepcopy


class JsonObject:
    """
    Objet dynamique pour gérer les structures JSON imbriquées.
    """

    def __init__(self, data=None):
        object.__setattr__(self, "_data", {})

        if data:
            for key, value in data.items():
                self._data[key] = self._convert(value)

    @staticmethod
    def _convert(value):
        if isinstance(value, dict):
            return JsonObject(value)

        if isinstance(value, list):
            return [JsonObject._convert(item) for item in value]

        return value

    def __getattr__(self, name):
        data = object.__getattribute__(self, "_data")

        if name in data:
            return data[name]

        raise AttributeError(name)

    def __setattr__(self, name, value):
        if name == "_data":
            object.__setattr__(self, name, value)
        else:
            self._data[name] = self._convert(value)

    def get_value(self, name, default=None):
        return self._data.get(name, default)

    def set_value(self, name, value):
        self._data[name] = self._convert(value)

    def to_dict(self):
        result = {}

        for key, value in self._data.items():
            if isinstance(value, JsonObject):
                result[key] = value.to_dict()

            elif isinstance(value, list):
                result[key] = [
                    item.to_dict() if isinstance(item, JsonObject)
                    else deepcopy(item)
                    for item in value
                ]

            else:
                result[key] = deepcopy(value)

        return result


class BaseModule(JsonObject):
    """
    Classe de base commune à tous les modules RETROLIFE.
    """

    DEFAULTS = {}

    def __init__(self, data=None, **kwargs):
        values = deepcopy(self.DEFAULTS)

        if data:
            if not isinstance(data, dict):
                raise TypeError("Les données doivent être un dictionnaire.")

            values.update(data)

        values.update(kwargs)

        super().__init__(values)

    @classmethod
    def from_dict(cls, data):
        if data is None:
            return cls()

        if not isinstance(data, dict):
            raise TypeError(
                f"{cls.__name__} doit être initialisé avec un dictionnaire."
            )

        return cls(data)

    def __repr__(self):
        return f"{self.__class__.__name__}({self.to_dict()})"
