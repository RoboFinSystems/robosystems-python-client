from typing import Any, Optional

from pydantic import Field

from .base_model import BaseModel


class GetInvestorStandardization(BaseModel):
  standardization: Optional["GetInvestorStandardizationStandardization"]


class GetInvestorStandardizationStandardization(BaseModel):
  report_id: str = Field(alias="reportId")
  entity_id: Optional[str] = Field(alias="entityId")
  period_end: Optional[str] = Field(alias="periodEnd")
  source_report_id: Optional[str] = Field(alias="sourceReportId")
  source_missing: bool = Field(alias="sourceMissing")
  mapping_id: Optional[str] = Field(alias="mappingId")
  mapping_version: Optional[int] = Field(alias="mappingVersion")
  mapping_status: Optional[str] = Field(alias="mappingStatus")
  target_taxonomy_id: Optional[str] = Field(alias="targetTaxonomyId")
  target_version: Optional[str] = Field(alias="targetVersion")
  checks: list["GetInvestorStandardizationStandardizationChecks"]
  coverage: Any
  left: list["GetInvestorStandardizationStandardizationLeft"]
  problems: list[str]
  warnings: list[str]
  earlier_periods: list["GetInvestorStandardizationStandardizationEarlierPeriods"] = (
    Field(alias="earlierPeriods")
  )


class GetInvestorStandardizationStandardizationChecks(BaseModel):
  check: str
  ok: bool
  detail: str
  exact: Optional[bool]
  difference: Optional[float]


class GetInvestorStandardizationStandardizationLeft(BaseModel):
  element: str
  name: Optional[str]
  value: float
  is_total: bool = Field(alias="isTotal")


class GetInvestorStandardizationStandardizationEarlierPeriods(BaseModel):
  period_start: Optional[str] = Field(alias="periodStart")
  period_end: str = Field(alias="periodEnd")
  checks: list["GetInvestorStandardizationStandardizationEarlierPeriodsChecks"]
  problems: list[str]
  warnings: list[str]


class GetInvestorStandardizationStandardizationEarlierPeriodsChecks(BaseModel):
  check: str
  ok: bool
  detail: str
  exact: Optional[bool]
  difference: Optional[float]


GetInvestorStandardization.model_rebuild()
GetInvestorStandardizationStandardization.model_rebuild()
GetInvestorStandardizationStandardizationEarlierPeriods.model_rebuild()
