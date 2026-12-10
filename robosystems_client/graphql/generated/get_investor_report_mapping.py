from typing import Any, Optional

from pydantic import Field

from .base_model import BaseModel


class GetInvestorReportMapping(BaseModel):
  report_mapping: Optional["GetInvestorReportMappingReportMapping"] = Field(
    alias="reportMapping"
  )


class GetInvestorReportMappingReportMapping(BaseModel):
  mapping_id: str = Field(alias="mappingId")
  entity_id: str = Field(alias="entityId")
  target_taxonomy_id: str = Field(alias="targetTaxonomyId")
  version: int
  status: str
  suggested_by: Optional[str] = Field(alias="suggestedBy")
  reviewed_by: Optional[str] = Field(alias="reviewedBy")
  reviewed_at: Optional[str] = Field(alias="reviewedAt")
  review_note: Optional[str] = Field(alias="reviewNote")
  periods: list[str]
  rules: list["GetInvestorReportMappingReportMappingRules"]
  ties: list["GetInvestorReportMappingReportMappingTies"]
  by_period: list["GetInvestorReportMappingReportMappingByPeriod"] = Field(
    alias="byPeriod"
  )
  problems: list[str]


class GetInvestorReportMappingReportMappingRules(BaseModel):
  target: str
  name: Optional[str]
  kind: str
  values: Any
  terms: list["GetInvestorReportMappingReportMappingRulesTerms"]
  absent: Optional[str]
  note: Optional[str]
  remainder: Optional["GetInvestorReportMappingReportMappingRulesRemainder"]
  computed_from: Optional[
    list["GetInvestorReportMappingReportMappingRulesComputedFrom"]
  ] = Field(alias="computedFrom")


class GetInvestorReportMappingReportMappingRulesTerms(BaseModel):
  element: str
  name: Optional[str]
  weight: float
  values: Any


class GetInvestorReportMappingReportMappingRulesRemainder(BaseModel):
  reported: str
  of: str


class GetInvestorReportMappingReportMappingRulesComputedFrom(BaseModel):
  element: str
  weight: float


class GetInvestorReportMappingReportMappingTies(BaseModel):
  target: str
  reported: list["GetInvestorReportMappingReportMappingTiesReported"]


class GetInvestorReportMappingReportMappingTiesReported(BaseModel):
  element: str
  weight: float


class GetInvestorReportMappingReportMappingByPeriod(BaseModel):
  period_end: str = Field(alias="periodEnd")
  checks: list["GetInvestorReportMappingReportMappingByPeriodChecks"]
  left: list["GetInvestorReportMappingReportMappingByPeriodLeft"]


class GetInvestorReportMappingReportMappingByPeriodChecks(BaseModel):
  check: str
  ok: bool
  detail: str
  exact: Optional[bool]
  difference: Optional[float]


class GetInvestorReportMappingReportMappingByPeriodLeft(BaseModel):
  element: str
  name: Optional[str]
  value: float
  is_total: bool = Field(alias="isTotal")


GetInvestorReportMapping.model_rebuild()
GetInvestorReportMappingReportMapping.model_rebuild()
GetInvestorReportMappingReportMappingRules.model_rebuild()
GetInvestorReportMappingReportMappingTies.model_rebuild()
GetInvestorReportMappingReportMappingByPeriod.model_rebuild()
