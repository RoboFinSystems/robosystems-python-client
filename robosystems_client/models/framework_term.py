from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="FrameworkTerm")


@_attrs_define
class FrameworkTerm:
  """A term of a framework total.

  Attributes:
      element (str): The term's qname.
      weight (float): 1 adds, -1 subtracts.
  """

  element: str
  weight: float

  def to_dict(self) -> dict[str, Any]:
    element = self.element

    weight = self.weight

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "element": element,
        "weight": weight,
      }
    )

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    element = d.pop("element")

    weight = d.pop("weight")

    framework_term = cls(
      element=element,
      weight=weight,
    )

    return framework_term
