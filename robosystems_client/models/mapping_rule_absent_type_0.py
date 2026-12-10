from enum import Enum


class MappingRuleAbsentType0(str, Enum):
  ELSEWHERE = "elsewhere"
  NONE = "none"

  def __str__(self) -> str:
    return str(self.value)
