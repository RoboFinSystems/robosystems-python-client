from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="UnaccountedValue")


@_attrs_define
class UnaccountedValue:
  """A value on the face of the received report the mapping does not
  account for.

      Attributes:
          element (str): The reported element's qname.
          value (float): Its value for the period.
          is_total (bool): Whether the report sums other lines into it.
          name (None | str | Unset): Its label in the report.
  """

  element: str
  value: float
  is_total: bool
  name: None | str | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    element = self.element

    value = self.value

    is_total = self.is_total

    name: None | str | Unset
    if isinstance(self.name, Unset):
      name = UNSET
    else:
      name = self.name

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "element": element,
        "value": value,
        "is_total": is_total,
      }
    )
    if name is not UNSET:
      field_dict["name"] = name

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    element = d.pop("element")

    value = d.pop("value")

    is_total = d.pop("is_total")

    def _parse_name(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    name = _parse_name(d.pop("name", UNSET))

    unaccounted_value = cls(
      element=element,
      value=value,
      is_total=is_total,
      name=name,
    )

    return unaccounted_value
