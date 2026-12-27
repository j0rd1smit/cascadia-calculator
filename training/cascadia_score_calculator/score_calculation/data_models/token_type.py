import enum


class TokenType(enum.Enum):
    bear = "bear"
    fox = "fox"
    hawk = "hawk"
    wapiti = "wapiti"
    salmon = "salmon"

    @classmethod
    def has_value(cls, value):
        return value in cls._value2member_map_

    @classmethod
    def values(cls):
        return [e.value for e in cls]

    def __str__(self):
        return self.value







