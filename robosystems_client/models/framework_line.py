from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="FrameworkLine")


@_attrs_define
class FrameworkLine:
  """One framework line or total, with its value for a period.

  Attributes:
      element (str): The framework element's qname.
      kind (str): `line` (filled by the mapping) or `total`.
      status (str): How the value was reached, or why there is none: `mapped`, `computed`, `remainder`, `none
          reported` (the rule says the company has none, in a statement the period states), `not read yet` (the rule names
          no reported line), `not stated` (the period does not state the statement and not every reported line of the rule
          has a value), `no rule`, or `not available: needs …`.
      name (None | str | Unset): Its label.
      value (float | None | Unset): Null when the value is not available.
  """

  element: str
  kind: str
  status: str
  name: None | str | Unset = UNSET
  value: float | None | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    element = self.element

    kind = self.kind

    status = self.status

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

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "element": element,
        "kind": kind,
        "status": status,
      }
    )
    if name is not UNSET:
      field_dict["name"] = name
    if value is not UNSET:
      field_dict["value"] = value

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    element = d.pop("element")

    kind = d.pop("kind")

    status = d.pop("status")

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

    framework_line = cls(
      element=element,
      kind=kind,
      status=status,
      name=name,
      value=value,
    )

    return framework_line
