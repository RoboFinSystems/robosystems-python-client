from typing import Optional

from pydantic import Field

from .base_model import BaseModel


class ListInvestorReportMappings(BaseModel):
  report_mappings: Optional["ListInvestorReportMappingsReportMappings"] = Field(
    alias="reportMappings"
  )


class ListInvestorReportMappingsReportMappings(BaseModel):
  mappings: list["ListInvestorReportMappingsReportMappingsMappings"]


class ListInvestorReportMappingsReportMappingsMappings(BaseModel):
  mapping_id: str = Field(alias="mappingId")
  entity_id: str = Field(alias="entityId")
  entity_name: Optional[str] = Field(alias="entityName")
  target_taxonomy_id: str = Field(alias="targetTaxonomyId")
  version: int
  status: str
  reviewed_by: Optional[str] = Field(alias="reviewedBy")
  reviewed_at: Optional[str] = Field(alias="reviewedAt")
  rule_count: int = Field(alias="ruleCount")
  standardized_reports: list[
    "ListInvestorReportMappingsReportMappingsMappingsStandardizedReports"
  ] = Field(alias="standardizedReports")


class ListInvestorReportMappingsReportMappingsMappingsStandardizedReports(BaseModel):
  report_id: str = Field(alias="reportId")
  source_report_id: Optional[str] = Field(alias="sourceReportId")
  period_end: Optional[str] = Field(alias="periodEnd")
  mapping_version: Optional[int] = Field(alias="mappingVersion")


ListInvestorReportMappings.model_rebuild()
ListInvestorReportMappingsReportMappings.model_rebuild()
ListInvestorReportMappingsReportMappingsMappings.model_rebuild()
