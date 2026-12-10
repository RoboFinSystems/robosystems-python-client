from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="PreviewReportMappingRequest")


@_attrs_define
class PreviewReportMappingRequest:
  """CQRS body for `POST /operations/preview-report-mapping`.

  Attributes:
      mapping_id (str): The mapping to read.
      report_id (None | str | Unset): A received report of the same company. With it, each line and each reported term
          carries its value in every period the report states, and the checks of a dry run are returned.
      period_end (datetime.date | None | Unset): The latest period to show. Defaults to the report's own.
      period_start (datetime.date | None | Unset):
      unit (None | str | Unset):
      stated_in (float | None | Unset):
      face_sections (list[str] | Unset):
  """

  mapping_id: str
  report_id: None | str | Unset = UNSET
  period_end: datetime.date | None | Unset = UNSET
  period_start: datetime.date | None | Unset = UNSET
  unit: None | str | Unset = UNSET
  stated_in: float | None | Unset = UNSET
  face_sections: list[str] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    mapping_id = self.mapping_id

    report_id: None | str | Unset
    if isinstance(self.report_id, Unset):
      report_id = UNSET
    else:
      report_id = self.report_id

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

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "mapping_id": mapping_id,
      }
    )
    if report_id is not UNSET:
      field_dict["report_id"] = report_id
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

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    mapping_id = d.pop("mapping_id")

    def _parse_report_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    report_id = _parse_report_id(d.pop("report_id", UNSET))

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

    preview_report_mapping_request = cls(
      mapping_id=mapping_id,
      report_id=report_id,
      period_end=period_end,
      period_start=period_start,
      unit=unit,
      stated_in=stated_in,
      face_sections=face_sections,
    )

    preview_report_mapping_request.additional_properties = d
    return preview_report_mapping_request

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
