from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="AdjustmentEntry")


@_attrs_define
class AdjustmentEntry:
  """One adjustment in a period's register, standing or not.

  Attributes:
      id (str): The adjustment's id, which is its fact's id.
      element (str): The framework line it is on.
      amount (float): What it adds to the line, signed.
      reason (None | str | Unset): Why, in the analyst's words.
      category (None | str | Unset): The kind of adjustment.
      period_start (None | str | Unset): The start of the window it was made on, for a flow.
      created_by (None | str | Unset): Who recorded it.
      created_at (None | str | Unset): When it was recorded.
      suggested_by (None | str | Unset): What proposed it, when not the one who recorded it.
      supersedes (None | str | Unset): The earlier adjustment it replaced.
      superseded_by (None | str | Unset): The adjustment that replaced it; it no longer stands.
      withdrawn_at (None | str | Unset): When it was withdrawn; it no longer stands.
      withdrawn_by (None | str | Unset): Who withdrew it.
      accepted_by (None | str | Unset): The person who read it and stands behind it.
      accepted_at (None | str | Unset): When it was accepted.
  """

  id: str
  element: str
  amount: float
  reason: None | str | Unset = UNSET
  category: None | str | Unset = UNSET
  period_start: None | str | Unset = UNSET
  created_by: None | str | Unset = UNSET
  created_at: None | str | Unset = UNSET
  suggested_by: None | str | Unset = UNSET
  supersedes: None | str | Unset = UNSET
  superseded_by: None | str | Unset = UNSET
  withdrawn_at: None | str | Unset = UNSET
  withdrawn_by: None | str | Unset = UNSET
  accepted_by: None | str | Unset = UNSET
  accepted_at: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    id = self.id

    element = self.element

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

    period_start: None | str | Unset
    if isinstance(self.period_start, Unset):
      period_start = UNSET
    else:
      period_start = self.period_start

    created_by: None | str | Unset
    if isinstance(self.created_by, Unset):
      created_by = UNSET
    else:
      created_by = self.created_by

    created_at: None | str | Unset
    if isinstance(self.created_at, Unset):
      created_at = UNSET
    else:
      created_at = self.created_at

    suggested_by: None | str | Unset
    if isinstance(self.suggested_by, Unset):
      suggested_by = UNSET
    else:
      suggested_by = self.suggested_by

    supersedes: None | str | Unset
    if isinstance(self.supersedes, Unset):
      supersedes = UNSET
    else:
      supersedes = self.supersedes

    superseded_by: None | str | Unset
    if isinstance(self.superseded_by, Unset):
      superseded_by = UNSET
    else:
      superseded_by = self.superseded_by

    withdrawn_at: None | str | Unset
    if isinstance(self.withdrawn_at, Unset):
      withdrawn_at = UNSET
    else:
      withdrawn_at = self.withdrawn_at

    withdrawn_by: None | str | Unset
    if isinstance(self.withdrawn_by, Unset):
      withdrawn_by = UNSET
    else:
      withdrawn_by = self.withdrawn_by

    accepted_by: None | str | Unset
    if isinstance(self.accepted_by, Unset):
      accepted_by = UNSET
    else:
      accepted_by = self.accepted_by

    accepted_at: None | str | Unset
    if isinstance(self.accepted_at, Unset):
      accepted_at = UNSET
    else:
      accepted_at = self.accepted_at

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "id": id,
        "element": element,
        "amount": amount,
      }
    )
    if reason is not UNSET:
      field_dict["reason"] = reason
    if category is not UNSET:
      field_dict["category"] = category
    if period_start is not UNSET:
      field_dict["period_start"] = period_start
    if created_by is not UNSET:
      field_dict["created_by"] = created_by
    if created_at is not UNSET:
      field_dict["created_at"] = created_at
    if suggested_by is not UNSET:
      field_dict["suggested_by"] = suggested_by
    if supersedes is not UNSET:
      field_dict["supersedes"] = supersedes
    if superseded_by is not UNSET:
      field_dict["superseded_by"] = superseded_by
    if withdrawn_at is not UNSET:
      field_dict["withdrawn_at"] = withdrawn_at
    if withdrawn_by is not UNSET:
      field_dict["withdrawn_by"] = withdrawn_by
    if accepted_by is not UNSET:
      field_dict["accepted_by"] = accepted_by
    if accepted_at is not UNSET:
      field_dict["accepted_at"] = accepted_at

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    id = d.pop("id")

    element = d.pop("element")

    amount = d.pop("amount")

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

    def _parse_period_start(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    period_start = _parse_period_start(d.pop("period_start", UNSET))

    def _parse_created_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    created_by = _parse_created_by(d.pop("created_by", UNSET))

    def _parse_created_at(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    created_at = _parse_created_at(d.pop("created_at", UNSET))

    def _parse_suggested_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    suggested_by = _parse_suggested_by(d.pop("suggested_by", UNSET))

    def _parse_supersedes(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    supersedes = _parse_supersedes(d.pop("supersedes", UNSET))

    def _parse_superseded_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    superseded_by = _parse_superseded_by(d.pop("superseded_by", UNSET))

    def _parse_withdrawn_at(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    withdrawn_at = _parse_withdrawn_at(d.pop("withdrawn_at", UNSET))

    def _parse_withdrawn_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    withdrawn_by = _parse_withdrawn_by(d.pop("withdrawn_by", UNSET))

    def _parse_accepted_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    accepted_by = _parse_accepted_by(d.pop("accepted_by", UNSET))

    def _parse_accepted_at(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    accepted_at = _parse_accepted_at(d.pop("accepted_at", UNSET))

    adjustment_entry = cls(
      id=id,
      element=element,
      amount=amount,
      reason=reason,
      category=category,
      period_start=period_start,
      created_by=created_by,
      created_at=created_at,
      suggested_by=suggested_by,
      supersedes=supersedes,
      superseded_by=superseded_by,
      withdrawn_at=withdrawn_at,
      withdrawn_by=withdrawn_by,
      accepted_by=accepted_by,
      accepted_at=accepted_at,
    )

    adjustment_entry.additional_properties = d
    return adjustment_entry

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
