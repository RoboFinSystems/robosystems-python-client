from enum import Enum


class MappingFixStatement(str, Enum):
  BALANCE = "balance"
  CASHFLOW = "cashflow"
  INCOME = "income"

  def __str__(self) -> str:
    return str(self.value)
