from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="MetricValue")


@_attrs_define
class MetricValue:
  """One of the framework's metrics computed for a period.

  Attributes:
      element (None | str | Unset): The metric's qname.
      name (None | str | Unset): Its label.
      value (float | None | Unset): The computed value.
      unit (None | str | Unset): A currency code for an amount, else `pure` or `days`.
  """

  element: None | str | Unset = UNSET
  name: None | str | Unset = UNSET
  value: float | None | Unset = UNSET
  unit: None | str | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    element: None | str | Unset
    if isinstance(self.element, Unset):
      element = UNSET
    else:
      element = self.element

    name: None | str | Unset
    if isinstance(self.name, Unset):
      name = UNSET
    else:
      name = self.name

    value: float | None | Unset
    if isinstance(self.value, Unset):
      value = UNSET
    else:
      value = self.value

    unit: None | str | Unset
    if isinstance(self.unit, Unset):
      unit = UNSET
    else:
      unit = self.unit

    field_dict: dict[str, Any] = {}

    field_dict.update({})
    if element is not UNSET:
      field_dict["element"] = element
    if name is not UNSET:
      field_dict["name"] = name
    if value is not UNSET:
      field_dict["value"] = value
    if unit is not UNSET:
      field_dict["unit"] = unit

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)

    def _parse_element(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    element = _parse_element(d.pop("element", UNSET))

    def _parse_name(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    name = _parse_name(d.pop("name", UNSET))

    def _parse_value(data: object) -> float | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(float | None | Unset, data)

    value = _parse_value(d.pop("value", UNSET))

    def _parse_unit(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    unit = _parse_unit(d.pop("unit", UNSET))

    metric_value = cls(
      element=element,
      name=name,
      value=value,
      unit=unit,
    )

    return metric_value
