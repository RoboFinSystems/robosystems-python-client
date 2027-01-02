from enum import Enum


class MappingFixMove(str, Enum):
  ANSWERED = "answered"
  IS = "is"
  IS_NOT = "is not"
  NO_VALUE = "no value"

  def __str__(self) -> str:
    return str(self.value)
