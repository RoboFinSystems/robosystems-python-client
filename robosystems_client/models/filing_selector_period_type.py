from enum import Enum


class FilingSelectorPeriodType(str, Enum):
  ANNUAL = "annual"
  QUARTERLY = "quarterly"

  def __str__(self) -> str:
    return str(self.value)
