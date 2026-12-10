from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="AdjustedLine")


@_attrs_define
class AdjustedLine:
  """A line or total an adjustment moves.

  Attributes:
      element (str): The framework element's qname.
      kind (str): `line` or `total`.
      reported (float): The standardized value.
      adjustment (float): What the standing adjustments add.
      adjusted (float): Reported plus adjustment.
      reported_fact_id (str): The standardized fact it starts from.
      name (None | str | Unset): Its label.
      fact_id (None | str | Unset): The adjusted fact, once it has been written.
      adjustment_ids (list[str] | Unset): The adjustments that move it.
      weights (list[float] | Unset): The weight each of those enters at, in the same order.
  """

  element: str
  kind: str
  reported: float
  adjustment: float
  adjusted: float
  reported_fact_id: str
  name: None | str | Unset = UNSET
  fact_id: None | str | Unset = UNSET
  adjustment_ids: list[str] | Unset = UNSET
  weights: list[float] | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    element = self.element

    kind = self.kind

    reported = self.reported

    adjustment = self.adjustment

    adjusted = self.adjusted

    reported_fact_id = self.reported_fact_id

    name: None | str | Unset
    if isinstance(self.name, Unset):
      name = UNSET
    else:
      name = self.name

    fact_id: None | str | Unset
    if isinstance(self.fact_id, Unset):
      fact_id = UNSET
    else:
      fact_id = self.fact_id

    adjustment_ids: list[str] | Unset = UNSET
    if not isinstance(self.adjustment_ids, Unset):
      adjustment_ids = self.adjustment_ids

    weights: list[float] | Unset = UNSET
    if not isinstance(self.weights, Unset):
      weights = self.weights

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "element": element,
        "kind": kind,
        "reported": reported,
        "adjustment": adjustment,
        "adjusted": adjusted,
        "reported_fact_id": reported_fact_id,
      }
    )
    if name is not UNSET:
      field_dict["name"] = name
    if fact_id is not UNSET:
      field_dict["fact_id"] = fact_id
    if adjustment_ids is not UNSET:
      field_dict["adjustment_ids"] = adjustment_ids
    if weights is not UNSET:
      field_dict["weights"] = weights

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    element = d.pop("element")

    kind = d.pop("kind")

    reported = d.pop("reported")

    adjustment = d.pop("adjustment")

    adjusted = d.pop("adjusted")

    reported_fact_id = d.pop("reported_fact_id")

    def _parse_name(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    name = _parse_name(d.pop("name", UNSET))

    def _parse_fact_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    fact_id = _parse_fact_id(d.pop("fact_id", UNSET))

    adjustment_ids = cast(list[str], d.pop("adjustment_ids", UNSET))

    weights = cast(list[float], d.pop("weights", UNSET))

    adjusted_line = cls(
      element=element,
      kind=kind,
      reported=reported,
      adjustment=adjustment,
      adjusted=adjusted,
      reported_fact_id=reported_fact_id,
      name=name,
      fact_id=fact_id,
      adjustment_ids=adjustment_ids,
      weights=weights,
    )

    return adjusted_line
