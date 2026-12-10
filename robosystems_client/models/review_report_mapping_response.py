from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ReviewReportMappingResponse")


@_attrs_define
class ReviewReportMappingResponse:
  """
  Attributes:
      mapping_id (str):
      entity_id (str):
      version (int):
      status (str):
      reviewed_by (None | str | Unset):
      reviewed_at (None | str | Unset):
      review_note (None | str | Unset):
  """

  mapping_id: str
  entity_id: str
  version: int
  status: str
  reviewed_by: None | str | Unset = UNSET
  reviewed_at: None | str | Unset = UNSET
  review_note: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    mapping_id = self.mapping_id

    entity_id = self.entity_id

    version = self.version

    status = self.status

    reviewed_by: None | str | Unset
    if isinstance(self.reviewed_by, Unset):
      reviewed_by = UNSET
    else:
      reviewed_by = self.reviewed_by

    reviewed_at: None | str | Unset
    if isinstance(self.reviewed_at, Unset):
      reviewed_at = UNSET
    else:
      reviewed_at = self.reviewed_at

    review_note: None | str | Unset
    if isinstance(self.review_note, Unset):
      review_note = UNSET
    else:
      review_note = self.review_note

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "mapping_id": mapping_id,
        "entity_id": entity_id,
        "version": version,
        "status": status,
      }
    )
    if reviewed_by is not UNSET:
      field_dict["reviewed_by"] = reviewed_by
    if reviewed_at is not UNSET:
      field_dict["reviewed_at"] = reviewed_at
    if review_note is not UNSET:
      field_dict["review_note"] = review_note

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    mapping_id = d.pop("mapping_id")

    entity_id = d.pop("entity_id")

    version = d.pop("version")

    status = d.pop("status")

    def _parse_reviewed_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    reviewed_by = _parse_reviewed_by(d.pop("reviewed_by", UNSET))

    def _parse_reviewed_at(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    reviewed_at = _parse_reviewed_at(d.pop("reviewed_at", UNSET))

    def _parse_review_note(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    review_note = _parse_review_note(d.pop("review_note", UNSET))

    review_report_mapping_response = cls(
      mapping_id=mapping_id,
      entity_id=entity_id,
      version=version,
      status=status,
      reviewed_by=reviewed_by,
      reviewed_at=reviewed_at,
      review_note=review_note,
    )

    review_report_mapping_response.additional_properties = d
    return review_report_mapping_response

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
