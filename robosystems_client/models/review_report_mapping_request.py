from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.review_report_mapping_request_status import (
  ReviewReportMappingRequestStatus,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="ReviewReportMappingRequest")


@_attrs_define
class ReviewReportMappingRequest:
  """CQRS body for `POST /operations/review-report-mapping`.

  Attributes:
      mapping_id (str): The mapping reviewed.
      status (ReviewReportMappingRequestStatus | Unset): `reviewed` records the review; `draft` takes one back.
          Default: ReviewReportMappingRequestStatus.REVIEWED.
      note (None | str | Unset): What the reviewer wants on record.
  """

  mapping_id: str
  status: ReviewReportMappingRequestStatus | Unset = (
    ReviewReportMappingRequestStatus.REVIEWED
  )
  note: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    mapping_id = self.mapping_id

    status: str | Unset = UNSET
    if not isinstance(self.status, Unset):
      status = self.status.value

    note: None | str | Unset
    if isinstance(self.note, Unset):
      note = UNSET
    else:
      note = self.note

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "mapping_id": mapping_id,
      }
    )
    if status is not UNSET:
      field_dict["status"] = status
    if note is not UNSET:
      field_dict["note"] = note

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    mapping_id = d.pop("mapping_id")

    _status = d.pop("status", UNSET)
    status: ReviewReportMappingRequestStatus | Unset
    if isinstance(_status, Unset):
      status = UNSET
    else:
      status = ReviewReportMappingRequestStatus(_status)

    def _parse_note(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    note = _parse_note(d.pop("note", UNSET))

    review_report_mapping_request = cls(
      mapping_id=mapping_id,
      status=status,
      note=note,
    )

    review_report_mapping_request.additional_properties = d
    return review_report_mapping_request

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
