from enum import Enum


class DisposeCheckRequestCategoryType0(str, Enum):
  OTHER = "other"
  READING_ERROR = "reading_error"
  ROUNDING = "rounding"
  SOURCE_BASES_MIXED = "source_bases_mixed"
  SOURCE_CALCULATION = "source_calculation"
  SOURCE_ERROR = "source_error"

  def __str__(self) -> str:
    return str(self.value)
