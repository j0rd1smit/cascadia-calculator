import enum


@enum.unique
class HabitatType(enum.Enum):
    FOREST = "forest"
    MOUNTAIN = "mountain"
    WETLAND = "wetland"
    PRAIRIE = "prairie"
    RIVER = "river"

    @classmethod
    def has_value(cls, value):
        return value in cls._value2member_map_

    def __str__(self):
        return self.value

    @classmethod
    def values(cls):
        return [e.value for e in cls]