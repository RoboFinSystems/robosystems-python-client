from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ReportSumRow")


@_attrs_define
class ReportSumRow:
  """One term of a total the lines do not nest.

  Attributes:
      total (str): The total's concept qname.
      term (str): A concept that adds into it.
      weight (float | Unset): `1` adds, `-1` subtracts. Default: 1.0.
      group (None | str | Unset): A name for a second way of reaching the same total, checked on its own: net position
          as assets less liabilities, beside net position as its components.
  """

  total: str
  term: str
  weight: float | Unset = 1.0
  group: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    total = self.total

    term = self.term

    weight = self.weight

    group: None | str | Unset
    if isinstance(self.group, Unset):
      group = UNSET
    else:
      group = self.group

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "total": total,
        "term": term,
      }
    )
    if weight is not UNSET:
      field_dict["weight"] = weight
    if group is not UNSET:
      field_dict["group"] = group

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    total = d.pop("total")

    term = d.pop("term")

    weight = d.pop("weight", UNSET)

    def _parse_group(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    group = _parse_group(d.pop("group", UNSET))

    report_sum_row = cls(
      total=total,
      term=term,
      weight=weight,
      group=group,
    )

    report_sum_row.additional_properties = d
    return report_sum_row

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
