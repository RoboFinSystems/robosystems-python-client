from typing import Any, Optional

from pydantic import Field

from .base_model import BaseModel


class GetInvestorCheckDispositions(BaseModel):
  check_dispositions: Optional["GetInvestorCheckDispositionsCheckDispositions"] = Field(
    alias="checkDispositions"
  )


class GetInvestorCheckDispositionsCheckDispositions(BaseModel):
  report_id: str = Field(alias="reportId")
  entity_id: str = Field(alias="entityId")
  disposition_id: Optional[str] = Field(alias="dispositionId")
  failing: int
  disposed: int
  accepted: int
  checks: list["GetInvestorCheckDispositionsCheckDispositionsChecks"]
  dispositions: list["GetInvestorCheckDispositionsCheckDispositionsDispositions"]


class GetInvestorCheckDispositionsCheckDispositionsChecks(BaseModel):
  total: Optional[str]
  calc_group: str = Field(alias="calcGroup")
  section: Optional[str]
  message: Optional[str]
  tolerance: Optional[float]
  differences: Any
  holds: Optional[bool]
  disposition: Optional[
    "GetInvestorCheckDispositionsCheckDispositionsChecksDisposition"
  ]


class GetInvestorCheckDispositionsCheckDispositionsChecksDisposition(BaseModel):
  id: str
  total: Optional[str]
  calc_group: str = Field(alias="calcGroup")
  section: Optional[str]
  differences: Any
  category: Optional[str]
  reason: Optional[str]
  created_by: Optional[str] = Field(alias="createdBy")
  created_at: Optional[str] = Field(alias="createdAt")
  suggested_by: Optional[str] = Field(alias="suggestedBy")
  supersedes: Optional[str]
  superseded_by: Optional[str] = Field(alias="supersededBy")
  withdrawn_at: Optional[str] = Field(alias="withdrawnAt")
  withdrawn_by: Optional[str] = Field(alias="withdrawnBy")
  accepted_by: Optional[str] = Field(alias="acceptedBy")
  accepted_at: Optional[str] = Field(alias="acceptedAt")


class GetInvestorCheckDispositionsCheckDispositionsDispositions(BaseModel):
  id: str
  total: Optional[str]
  calc_group: str = Field(alias="calcGroup")
  section: Optional[str]
  differences: Any
  category: Optional[str]
  reason: Optional[str]
  created_by: Optional[str] = Field(alias="createdBy")
  created_at: Optional[str] = Field(alias="createdAt")
  suggested_by: Optional[str] = Field(alias="suggestedBy")
  supersedes: Optional[str]
  superseded_by: Optional[str] = Field(alias="supersededBy")
  withdrawn_at: Optional[str] = Field(alias="withdrawnAt")
  withdrawn_by: Optional[str] = Field(alias="withdrawnBy")
  accepted_by: Optional[str] = Field(alias="acceptedBy")
  accepted_at: Optional[str] = Field(alias="acceptedAt")


GetInvestorCheckDispositions.model_rebuild()
GetInvestorCheckDispositionsCheckDispositions.model_rebuild()
GetInvestorCheckDispositionsCheckDispositionsChecks.model_rebuild()
