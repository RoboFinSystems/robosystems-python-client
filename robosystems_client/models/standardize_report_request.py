from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="StandardizeReportRequest")


@_attrs_define
class StandardizeReportRequest:
  """CQRS body for `POST /operations/standardize-report`.

  Attributes:
      report_id (str): The received report to standardize.
      mapping_id (str): The company's mapping (see `set-report-mapping`).
      period_end (datetime.date | None | Unset): The period to standardize. Defaults to the report's own.
      period_start (datetime.date | None | Unset): Start of the period for flows. Defaults to the year the report
          states.
      unit (None | str | Unset): Currency code. Defaults to the report's own.
      stated_in (float | None | Unset): The unit the report rounds to (1000000 for millions). Defaults to the
          precision most of the period's values state, and to 1 where none says. A check allows half of it for each value
          summed.
      face_sections (list[str] | Unset): Names of the report's primary statements, for a report whose sections do not
          say which they are. A section typed as a statement, or titled as one the way a filing's are, is found without
          being named. With no primary statement found, `coverage` and `left` are empty and a warning says they were not
          checked.
      store_with_failures (bool | Unset): Store the result even when a check fails. Default: False.
      all_periods (bool | Unset): Also standardize each earlier period the report states, into the same stored report,
          one column per period. An earlier period is kept when the mapping fills at least one of the framework's
          statements whole; its checks are returned and do not stop the report being stored. Default: False.
      dry_run (bool | Unset): Check and report, storing nothing. Default: False.
      replace_reviewed (bool | Unset): Replace the standardized report the company already has for the period and
          framework when it was made through a reviewed mapping. Set it false to have the call refused instead, with
          nothing changed: for a caller that standardizes with nobody watching. A report made through a draft is replaced
          either way. Default: True.
  """

  report_id: str
  mapping_id: str
  period_end: datetime.date | None | Unset = UNSET
  period_start: datetime.date | None | Unset = UNSET
  unit: None | str | Unset = UNSET
  stated_in: float | None | Unset = UNSET
  face_sections: list[str] | Unset = UNSET
  store_with_failures: bool | Unset = False
  all_periods: bool | Unset = False
  dry_run: bool | Unset = False
  replace_reviewed: bool | Unset = True
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    report_id = self.report_id

    mapping_id = self.mapping_id

    period_end: None | str | Unset
    if isinstance(self.period_end, Unset):
      period_end = UNSET
    elif isinstance(self.period_end, datetime.date):
      period_end = self.period_end.isoformat()
    else:
      period_end = self.period_end

    period_start: None | str | Unset
    if isinstance(self.period_start, Unset):
      period_start = UNSET
    elif isinstance(self.period_start, datetime.date):
      period_start = self.period_start.isoformat()
    else:
      period_start = self.period_start

    unit: None | str | Unset
    if isinstance(self.unit, Unset):
      unit = UNSET
    else:
      unit = self.unit

    stated_in: float | None | Unset
    if isinstance(self.stated_in, Unset):
      stated_in = UNSET
    else:
      stated_in = self.stated_in

    face_sections: list[str] | Unset = UNSET
    if not isinstance(self.face_sections, Unset):
      face_sections = self.face_sections

    store_with_failures = self.store_with_failures

    all_periods = self.all_periods

    dry_run = self.dry_run

    replace_reviewed = self.replace_reviewed

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "report_id": report_id,
        "mapping_id": mapping_id,
      }
    )
    if period_end is not UNSET:
      field_dict["period_end"] = period_end
    if period_start is not UNSET:
      field_dict["period_start"] = period_start
    if unit is not UNSET:
      field_dict["unit"] = unit
    if stated_in is not UNSET:
      field_dict["stated_in"] = stated_in
    if face_sections is not UNSET:
      field_dict["face_sections"] = face_sections
    if store_with_failures is not UNSET:
      field_dict["store_with_failures"] = store_with_failures
    if all_periods is not UNSET:
      field_dict["all_periods"] = all_periods
    if dry_run is not UNSET:
      field_dict["dry_run"] = dry_run
    if replace_reviewed is not UNSET:
      field_dict["replace_reviewed"] = replace_reviewed

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    report_id = d.pop("report_id")

    mapping_id = d.pop("mapping_id")

    def _parse_period_end(data: object) -> datetime.date | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        period_end_type_0 = datetime.date.fromisoformat(data)

        return period_end_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(datetime.date | None | Unset, data)

    period_end = _parse_period_end(d.pop("period_end", UNSET))

    def _parse_period_start(data: object) -> datetime.date | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        period_start_type_0 = datetime.date.fromisoformat(data)

        return period_start_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(datetime.date | None | Unset, data)

    period_start = _parse_period_start(d.pop("period_start", UNSET))

    def _parse_unit(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    unit = _parse_unit(d.pop("unit", UNSET))

    def _parse_stated_in(data: object) -> float | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(float | None | Unset, data)

    stated_in = _parse_stated_in(d.pop("stated_in", UNSET))

    face_sections = cast(list[str], d.pop("face_sections", UNSET))

    store_with_failures = d.pop("store_with_failures", UNSET)

    all_periods = d.pop("all_periods", UNSET)

    dry_run = d.pop("dry_run", UNSET)

    replace_reviewed = d.pop("replace_reviewed", UNSET)

    standardize_report_request = cls(
      report_id=report_id,
      mapping_id=mapping_id,
      period_end=period_end,
      period_start=period_start,
      unit=unit,
      stated_in=stated_in,
      face_sections=face_sections,
      store_with_failures=store_with_failures,
      all_periods=all_periods,
      dry_run=dry_run,
      replace_reviewed=replace_reviewed,
    )

    standardize_report_request.additional_properties = d
    return standardize_report_request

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
