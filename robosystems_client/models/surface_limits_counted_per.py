from enum import Enum


class SurfaceLimitsCountedPer(str, Enum):
  GRAPH = "graph"
  USER = "user"

  def __str__(self) -> str:
    return str(self.value)
