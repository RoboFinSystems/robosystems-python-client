from enum import Enum


class AlterSubgraphTableOpAction(str, Enum):
  ADD_PROPERTY = "add_property"
  DROP_PROPERTY = "drop_property"
  RENAME_PROPERTY = "rename_property"

  def __str__(self) -> str:
    return str(self.value)
