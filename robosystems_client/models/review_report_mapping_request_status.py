from enum import Enum


class ReviewReportMappingRequestStatus(str, Enum):
  DRAFT = "draft"
  REVIEWED = "reviewed"

  def __str__(self) -> str:
    return str(self.value)
