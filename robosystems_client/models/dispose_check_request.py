from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.dispose_check_request_category_type_0 import (
  DisposeCheckRequestCategoryType0,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="DisposeCheckRequest")


@_attrs_define
class DisposeCheckRequest:
  """CQRS body for `POST /operations/dispose-check`.

  Attributes:
      report_id (str): The received report whose check fails.
      total (None | str | Unset): The total that does not foot, by qname.
      calc_group (None | str | Unset): The calculation group, when the report states the total two ways.
      category (DisposeCheckRequestCategoryType0 | None | Unset): What the difference is: the source's own calculation
          does not match the table it prints (a line left out, or one counted that is not printed), or mixes two bases;
          rounding; an error in the reading; an error in the source's number; or something else.
      reason (None | str | Unset): What was found, in the reviewer's words.
      supersedes (None | str | Unset): An earlier disposition on the same total that this one replaces. With no
          `total`, the earlier one is withdrawn.
      suggested_by (None | str | Unset): What drafted the disposition, when it is not the caller (e.g. `ai`).
      accept (None | str | Unset): A standing disposition the caller has read and accepts. Recorded on it with who and
          when; a first acceptance is kept. One judged on a difference the report no longer shows is replaced, not
          accepted.
  """

  report_id: str
  total: None | str | Unset = UNSET
  calc_group: None | str | Unset = UNSET
  category: DisposeCheckRequestCategoryType0 | None | Unset = UNSET
  reason: None | str | Unset = UNSET
  supersedes: None | str | Unset = UNSET
  suggested_by: None | str | Unset = UNSET
  accept: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    report_id = self.report_id

    total: None | str | Unset
    if isinstance(self.total, Unset):
      total = UNSET
    else:
      total = self.total

    calc_group: None | str | Unset
    if isinstance(self.calc_group, Unset):
      calc_group = UNSET
    else:
      calc_group = self.calc_group

    category: None | str | Unset
    if isinstance(self.category, Unset):
      category = UNSET
    elif isinstance(self.category, DisposeCheckRequestCategoryType0):
      category = self.category.value
    else:
      category = self.category

    reason: None | str | Unset
    if isinstance(self.reason, Unset):
      reason = UNSET
    else:
      reason = self.reason

    supersedes: None | str | Unset
    if isinstance(self.supersedes, Unset):
      supersedes = UNSET
    else:
      supersedes = self.supersedes

    suggested_by: None | str | Unset
    if isinstance(self.suggested_by, Unset):
      suggested_by = UNSET
    else:
      suggested_by = self.suggested_by

    accept: None | str | Unset
    if isinstance(self.accept, Unset):
      accept = UNSET
    else:
      accept = self.accept

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "report_id": report_id,
      }
    )
    if total is not UNSET:
      field_dict["total"] = total
    if calc_group is not UNSET:
      field_dict["calc_group"] = calc_group
    if category is not UNSET:
      field_dict["category"] = category
    if reason is not UNSET:
      field_dict["reason"] = reason
    if supersedes is not UNSET:
      field_dict["supersedes"] = supersedes
    if suggested_by is not UNSET:
      field_dict["suggested_by"] = suggested_by
    if accept is not UNSET:
      field_dict["accept"] = accept

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    report_id = d.pop("report_id")

    def _parse_total(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    total = _parse_total(d.pop("total", UNSET))

    def _parse_calc_group(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    calc_group = _parse_calc_group(d.pop("calc_group", UNSET))

    def _parse_category(
      data: object,
    ) -> DisposeCheckRequestCategoryType0 | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        category_type_0 = DisposeCheckRequestCategoryType0(data)

        return category_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(DisposeCheckRequestCategoryType0 | None | Unset, data)

    category = _parse_category(d.pop("category", UNSET))

    def _parse_reason(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    reason = _parse_reason(d.pop("reason", UNSET))

    def _parse_supersedes(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    supersedes = _parse_supersedes(d.pop("supersedes", UNSET))

    def _parse_suggested_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    suggested_by = _parse_suggested_by(d.pop("suggested_by", UNSET))

    def _parse_accept(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    accept = _parse_accept(d.pop("accept", UNSET))

    dispose_check_request = cls(
      report_id=report_id,
      total=total,
      calc_group=calc_group,
      category=category,
      reason=reason,
      supersedes=supersedes,
      suggested_by=suggested_by,
      accept=accept,
    )

    dispose_check_request.additional_properties = d
    return dispose_check_request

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
