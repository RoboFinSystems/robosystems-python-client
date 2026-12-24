from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.framework_line import FrameworkLine
  from ..models.metric_skipped import MetricSkipped
  from ..models.metric_value import MetricValue
  from ..models.replaced_standardized_report import ReplacedStandardizedReport
  from ..models.standardization_check import StandardizationCheck
  from ..models.standardize_report_response_coverage import (
    StandardizeReportResponseCoverage,
  )
  from ..models.standardized_period import StandardizedPeriod
  from ..models.unaccounted_value import UnaccountedValue


T = TypeVar("T", bound="StandardizeReportResponse")


@_attrs_define
class StandardizeReportResponse:
  """
  Attributes:
      dry_run (bool):
      source_report_id (str):
      entity_id (str):
      mapping_id (str):
      mapping_version (int):
      period_start (datetime.date | None):
      period_end (datetime.date):
      unit (str):
      report_id (None | str | Unset): The standardized report, when one was stored.
      lines (list[FrameworkLine] | Unset): Each framework line and total, with its value.
      checks (list[StandardizationCheck] | Unset):
      checks_held (int | Unset):  Default: 0.
      coverage (StandardizeReportResponseCoverage | Unset): The report's face values by how the mapping accounts for
          them.
      left (list[UnaccountedValue] | Unset): Face values the mapping does not account for.
      problems (list[str] | Unset):
      warnings (list[str] | Unset): Lines mapped or tied to that the received report itself does not foot, and a note
          when no primary statement was identified, so `left` was not checked. The result is still stored; the weak point
          is named.
      metrics (list[MetricValue] | Unset): The framework's metrics computed over the stored values for the period.
          Empty on a dry run and when nothing was stored.
      metrics_skipped (list[MetricSkipped] | Unset): Metrics not computed, each with the inputs it lacks.
      periods (list[StandardizedPeriod] | Unset): Each earlier period standardized with it (see `all_periods`): its
          lines, checks, coverage, what the mapping leaves, problems and warnings, and when stored its metrics. A check on
          a statement the period does not state is left out.
      replaced_report_ids (list[str] | Unset): The standardized report this one replaced: the company's earlier one
          for the same period and framework. On a dry run, the one a store would replace.
      replaced (list[ReplacedStandardizedReport] | Unset): The same reports, each with the mapping it was made through
          and whether that mapping had been reviewed.
  """

  dry_run: bool
  source_report_id: str
  entity_id: str
  mapping_id: str
  mapping_version: int
  period_start: datetime.date | None
  period_end: datetime.date
  unit: str
  report_id: None | str | Unset = UNSET
  lines: list[FrameworkLine] | Unset = UNSET
  checks: list[StandardizationCheck] | Unset = UNSET
  checks_held: int | Unset = 0
  coverage: StandardizeReportResponseCoverage | Unset = UNSET
  left: list[UnaccountedValue] | Unset = UNSET
  problems: list[str] | Unset = UNSET
  warnings: list[str] | Unset = UNSET
  metrics: list[MetricValue] | Unset = UNSET
  metrics_skipped: list[MetricSkipped] | Unset = UNSET
  periods: list[StandardizedPeriod] | Unset = UNSET
  replaced_report_ids: list[str] | Unset = UNSET
  replaced: list[ReplacedStandardizedReport] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    dry_run = self.dry_run

    source_report_id = self.source_report_id

    entity_id = self.entity_id

    mapping_id = self.mapping_id

    mapping_version = self.mapping_version

    period_start: None | str
    if isinstance(self.period_start, datetime.date):
      period_start = self.period_start.isoformat()
    else:
      period_start = self.period_start

    period_end = self.period_end.isoformat()

    unit = self.unit

    report_id: None | str | Unset
    if isinstance(self.report_id, Unset):
      report_id = UNSET
    else:
      report_id = self.report_id

    lines: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.lines, Unset):
      lines = []
      for lines_item_data in self.lines:
        lines_item = lines_item_data.to_dict()
        lines.append(lines_item)

    checks: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.checks, Unset):
      checks = []
      for checks_item_data in self.checks:
        checks_item = checks_item_data.to_dict()
        checks.append(checks_item)

    checks_held = self.checks_held

    coverage: dict[str, Any] | Unset = UNSET
    if not isinstance(self.coverage, Unset):
      coverage = self.coverage.to_dict()

    left: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.left, Unset):
      left = []
      for left_item_data in self.left:
        left_item = left_item_data.to_dict()
        left.append(left_item)

    problems: list[str] | Unset = UNSET
    if not isinstance(self.problems, Unset):
      problems = self.problems

    warnings: list[str] | Unset = UNSET
    if not isinstance(self.warnings, Unset):
      warnings = self.warnings

    metrics: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.metrics, Unset):
      metrics = []
      for metrics_item_data in self.metrics:
        metrics_item = metrics_item_data.to_dict()
        metrics.append(metrics_item)

    metrics_skipped: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.metrics_skipped, Unset):
      metrics_skipped = []
      for metrics_skipped_item_data in self.metrics_skipped:
        metrics_skipped_item = metrics_skipped_item_data.to_dict()
        metrics_skipped.append(metrics_skipped_item)

    periods: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.periods, Unset):
      periods = []
      for periods_item_data in self.periods:
        periods_item = periods_item_data.to_dict()
        periods.append(periods_item)

    replaced_report_ids: list[str] | Unset = UNSET
    if not isinstance(self.replaced_report_ids, Unset):
      replaced_report_ids = self.replaced_report_ids

    replaced: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.replaced, Unset):
      replaced = []
      for replaced_item_data in self.replaced:
        replaced_item = replaced_item_data.to_dict()
        replaced.append(replaced_item)

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "dry_run": dry_run,
        "source_report_id": source_report_id,
        "entity_id": entity_id,
        "mapping_id": mapping_id,
        "mapping_version": mapping_version,
        "period_start": period_start,
        "period_end": period_end,
        "unit": unit,
      }
    )
    if report_id is not UNSET:
      field_dict["report_id"] = report_id
    if lines is not UNSET:
      field_dict["lines"] = lines
    if checks is not UNSET:
      field_dict["checks"] = checks
    if checks_held is not UNSET:
      field_dict["checks_held"] = checks_held
    if coverage is not UNSET:
      field_dict["coverage"] = coverage
    if left is not UNSET:
      field_dict["left"] = left
    if problems is not UNSET:
      field_dict["problems"] = problems
    if warnings is not UNSET:
      field_dict["warnings"] = warnings
    if metrics is not UNSET:
      field_dict["metrics"] = metrics
    if metrics_skipped is not UNSET:
      field_dict["metrics_skipped"] = metrics_skipped
    if periods is not UNSET:
      field_dict["periods"] = periods
    if replaced_report_ids is not UNSET:
      field_dict["replaced_report_ids"] = replaced_report_ids
    if replaced is not UNSET:
      field_dict["replaced"] = replaced

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.framework_line import FrameworkLine
    from ..models.metric_skipped import MetricSkipped
    from ..models.metric_value import MetricValue
    from ..models.replaced_standardized_report import ReplacedStandardizedReport
    from ..models.standardization_check import StandardizationCheck
    from ..models.standardize_report_response_coverage import (
      StandardizeReportResponseCoverage,
    )
    from ..models.standardized_period import StandardizedPeriod
    from ..models.unaccounted_value import UnaccountedValue

    d = dict(src_dict)
    dry_run = d.pop("dry_run")

    source_report_id = d.pop("source_report_id")

    entity_id = d.pop("entity_id")

    mapping_id = d.pop("mapping_id")

    mapping_version = d.pop("mapping_version")

    def _parse_period_start(data: object) -> datetime.date | None:
      if data is None:
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        period_start_type_0 = datetime.date.fromisoformat(data)

        return period_start_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(datetime.date | None, data)

    period_start = _parse_period_start(d.pop("period_start"))

    period_end = datetime.date.fromisoformat(d.pop("period_end"))

    unit = d.pop("unit")

    def _parse_report_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    report_id = _parse_report_id(d.pop("report_id", UNSET))

    _lines = d.pop("lines", UNSET)
    lines: list[FrameworkLine] | Unset = UNSET
    if _lines is not UNSET:
      lines = []
      for lines_item_data in _lines:
        lines_item = FrameworkLine.from_dict(lines_item_data)

        lines.append(lines_item)

    _checks = d.pop("checks", UNSET)
    checks: list[StandardizationCheck] | Unset = UNSET
    if _checks is not UNSET:
      checks = []
      for checks_item_data in _checks:
        checks_item = StandardizationCheck.from_dict(checks_item_data)

        checks.append(checks_item)

    checks_held = d.pop("checks_held", UNSET)

    _coverage = d.pop("coverage", UNSET)
    coverage: StandardizeReportResponseCoverage | Unset
    if isinstance(_coverage, Unset):
      coverage = UNSET
    else:
      coverage = StandardizeReportResponseCoverage.from_dict(_coverage)

    _left = d.pop("left", UNSET)
    left: list[UnaccountedValue] | Unset = UNSET
    if _left is not UNSET:
      left = []
      for left_item_data in _left:
        left_item = UnaccountedValue.from_dict(left_item_data)

        left.append(left_item)

    problems = cast(list[str], d.pop("problems", UNSET))

    warnings = cast(list[str], d.pop("warnings", UNSET))

    _metrics = d.pop("metrics", UNSET)
    metrics: list[MetricValue] | Unset = UNSET
    if _metrics is not UNSET:
      metrics = []
      for metrics_item_data in _metrics:
        metrics_item = MetricValue.from_dict(metrics_item_data)

        metrics.append(metrics_item)

    _metrics_skipped = d.pop("metrics_skipped", UNSET)
    metrics_skipped: list[MetricSkipped] | Unset = UNSET
    if _metrics_skipped is not UNSET:
      metrics_skipped = []
      for metrics_skipped_item_data in _metrics_skipped:
        metrics_skipped_item = MetricSkipped.from_dict(metrics_skipped_item_data)

        metrics_skipped.append(metrics_skipped_item)

    _periods = d.pop("periods", UNSET)
    periods: list[StandardizedPeriod] | Unset = UNSET
    if _periods is not UNSET:
      periods = []
      for periods_item_data in _periods:
        periods_item = StandardizedPeriod.from_dict(periods_item_data)

        periods.append(periods_item)

    replaced_report_ids = cast(list[str], d.pop("replaced_report_ids", UNSET))

    _replaced = d.pop("replaced", UNSET)
    replaced: list[ReplacedStandardizedReport] | Unset = UNSET
    if _replaced is not UNSET:
      replaced = []
      for replaced_item_data in _replaced:
        replaced_item = ReplacedStandardizedReport.from_dict(replaced_item_data)

        replaced.append(replaced_item)

    standardize_report_response = cls(
      dry_run=dry_run,
      source_report_id=source_report_id,
      entity_id=entity_id,
      mapping_id=mapping_id,
      mapping_version=mapping_version,
      period_start=period_start,
      period_end=period_end,
      unit=unit,
      report_id=report_id,
      lines=lines,
      checks=checks,
      checks_held=checks_held,
      coverage=coverage,
      left=left,
      problems=problems,
      warnings=warnings,
      metrics=metrics,
      metrics_skipped=metrics_skipped,
      periods=periods,
      replaced_report_ids=replaced_report_ids,
      replaced=replaced,
    )

    standardize_report_response.additional_properties = d
    return standardize_report_response

  @property
  def additional_keys(self) -> list[str]:
    return list(self.additional_properties.keys())

  def __getitem__(self, key: str) -> Any:
    return self.additional_properties[key]

  def __setitem__(self, key: str, value: Any) -> None:
    self.additional_properties[key] = value

  def __delitem__(self, key: str) -> None:
    del self.additional_properties[key]

  def __contains__(self, key: str) -> bool:
    return key in self.additional_properties
