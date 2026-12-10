from enum import Enum


class TaxonomyBlockElementRequestItemTypeType0(str, Enum):
  BOOLEAN = "boolean"
  DATE = "date"
  DAYS = "days"
  DECIMAL = "decimal"
  INTEGER = "integer"
  MONETARY = "monetary"
  MULTIPLE = "multiple"
  PERCENT = "percent"
  RATIO = "ratio"
  SHARES = "shares"
  STRING = "string"
  TEXT_BLOCK = "text_block"

  def __str__(self) -> str:
    return str(self.value)
