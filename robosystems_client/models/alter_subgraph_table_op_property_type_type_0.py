from enum import Enum


class AlterSubgraphTableOpPropertyTypeType0(str, Enum):
  BOOLEAN = "BOOLEAN"
  DOUBLE = "DOUBLE"
  INT32 = "INT32"
  INT64 = "INT64"
  STRING = "STRING"

  def __str__(self) -> str:
    return str(self.value)
