from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.mapping_term_values_values import MappingTermValuesValues


T = TypeVar("T", bound="MappingTermValues")


@_attrs_define
class MappingTermValues:
  """A reported line that fills a framework line, as a reviewer reads it.

  Attributes:
      element (str): The reported element's qname.
      weight (float): 1 adds, -1 subtracts.
      name (None | str | Unset): Its label in the report.
      values (MappingTermValuesValues | Unset): Its own value by period end.
  """

  element: str
  weight: float
  name: None | str | Unset = UNSET
  values: MappingTermValuesValues | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    element = self.element

    weight = self.weight

    name: None | str | Unset
    if isinstance(self.name, Unset):
      name = UNSET
    else:
      name = self.name

    values: dict[str, Any] | Unset = UNSET
    if not isinstance(self.values, Unset):
      values = self.values.to_dict()

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "element": element,
        "weight": weight,
      }
    )
    if name is not UNSET:
      field_dict["name"] = name
    if values is not UNSET:
      field_dict["values"] = values

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.mapping_term_values_values import MappingTermValuesValues

    d = dict(src_dict)
    element = d.pop("element")

    weight = d.pop("weight")

    def _parse_name(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    name = _parse_name(d.pop("name", UNSET))

    _values = d.pop("values", UNSET)
    values: MappingTermValuesValues | Unset
    if isinstance(_values, Unset):
      values = UNSET
    else:
      values = MappingTermValuesValues.from_dict(_values)

    mapping_term_values = cls(
      element=element,
      weight=weight,
      name=name,
      values=values,
    )

    return mapping_term_values
