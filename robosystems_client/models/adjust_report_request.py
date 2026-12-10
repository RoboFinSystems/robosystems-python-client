from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="AdjustReportRequest")


@_attrs_define
class AdjustReportRequest:
  """CQRS body for `POST /operations/adjust-report`.

  Attributes:
      report_id (str): The standardized report to adjust.
      period_end (datetime.date | None | Unset): The period the adjustment is on, for a report that states several.
          Defaults to the report's own.
      element (None | str | Unset): The framework line the adjustment is on, by qname. Never a total.
      amount (float | None | Unset): What to add to the line, signed, in the unit and scale the standardized report
          states the line in.
      reason (None | str | Unset): Why, in the analyst's words.
      category (None | str | Unset): The kind of adjustment, e.g. `impairment` or `restructuring`.
      supersedes (None | str | Unset): An earlier adjustment on the same line that this one replaces. With no
          `element`, the earlier one is withdrawn.
      suggested_by (None | str | Unset): What proposed the adjustment, when it is not the caller (e.g. `ai`).
      accept (None | str | Unset): A standing adjustment the caller has read and accepts. Recorded on it with who and
          when; the amounts do not change, and a first acceptance is kept.
  """

  report_id: str
  period_end: datetime.date | None | Unset = UNSET
  element: None | str | Unset = UNSET
  amount: float | None | Unset = UNSET
  reason: None | str | Unset = UNSET
  category: None | str | Unset = UNSET
  supersedes: None | str | Unset = UNSET
  suggested_by: None | str | Unset = UNSET
  accept: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    report_id = self.report_id

    period_end: None | str | Unset
    if isinstance(self.period_end, Unset):
      period_end = UNSET
    elif isinstance(self.period_end, datetime.date):
      period_end = self.period_end.isoformat()
    else:
      period_end = self.period_end

    element: None | str | Unset
    if isinstance(self.element, Unset):
      element = UNSET
    else:
      element = self.element

    amount: float | None | Unset
    if isinstance(self.amount, Unset):
      amount = UNSET
    else:
      amount = self.amount

    reason: None | str | Unset
    if isinstance(self.reason, Unset):
      reason = UNSET
    else:
      reason = self.reason

    category: None | str | Unset
    if isinstance(self.category, Unset):
      category = UNSET
    else:
      category = self.category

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
    if period_end is not UNSET:
      field_dict["period_end"] = period_end
    if element is not UNSET:
      field_dict["element"] = element
    if amount is not UNSET:
      field_dict["amount"] = amount
    if reason is not UNSET:
      field_dict["reason"] = reason
    if category is not UNSET:
      field_dict["category"] = category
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

    def _parse_element(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    element = _parse_element(d.pop("element", UNSET))

    def _parse_amount(data: object) -> float | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(float | None | Unset, data)

    amount = _parse_amount(d.pop("amount", UNSET))

    def _parse_reason(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    reason = _parse_reason(d.pop("reason", UNSET))

    def _parse_category(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    category = _parse_category(d.pop("category", UNSET))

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

    adjust_report_request = cls(
      report_id=report_id,
      period_end=period_end,
      element=element,
      amount=amount,
      reason=reason,
      category=category,
      supersedes=supersedes,
      suggested_by=suggested_by,
      accept=accept,
    )

    adjust_report_request.additional_properties = d
    return adjust_report_request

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
