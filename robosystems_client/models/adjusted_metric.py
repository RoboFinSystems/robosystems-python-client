from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="AdjustedMetric")


@_attrs_define
class AdjustedMetric:
  """A metric over the adjusted view, beside its reported value.

  Attributes:
      adjusted (float): The metric over the adjusted view.
      fact_id (str): The adjusted metric's fact.
      element (None | str | Unset): The metric's qname.
      name (None | str | Unset): Its label.
      reported (float | None | Unset): The metric over the standardized values.
      reported_fact_id (None | str | Unset): The reported metric's fact.
      formula (None | str | Unset): The metric's expression.
      source_fact_ids (list[str] | Unset): The facts the adjusted metric was computed from.
  """

  adjusted: float
  fact_id: str
  element: None | str | Unset = UNSET
  name: None | str | Unset = UNSET
  reported: float | None | Unset = UNSET
  reported_fact_id: None | str | Unset = UNSET
  formula: None | str | Unset = UNSET
  source_fact_ids: list[str] | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    adjusted = self.adjusted

    fact_id = self.fact_id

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

    reported: float | None | Unset
    if isinstance(self.reported, Unset):
      reported = UNSET
    else:
      reported = self.reported

    reported_fact_id: None | str | Unset
    if isinstance(self.reported_fact_id, Unset):
      reported_fact_id = UNSET
    else:
      reported_fact_id = self.reported_fact_id

    formula: None | str | Unset
    if isinstance(self.formula, Unset):
      formula = UNSET
    else:
      formula = self.formula

    source_fact_ids: list[str] | Unset = UNSET
    if not isinstance(self.source_fact_ids, Unset):
      source_fact_ids = self.source_fact_ids

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "adjusted": adjusted,
        "fact_id": fact_id,
      }
    )
    if element is not UNSET:
      field_dict["element"] = element
    if name is not UNSET:
      field_dict["name"] = name
    if reported is not UNSET:
      field_dict["reported"] = reported
    if reported_fact_id is not UNSET:
      field_dict["reported_fact_id"] = reported_fact_id
    if formula is not UNSET:
      field_dict["formula"] = formula
    if source_fact_ids is not UNSET:
      field_dict["source_fact_ids"] = source_fact_ids

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    adjusted = d.pop("adjusted")

    fact_id = d.pop("fact_id")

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

    def _parse_reported(data: object) -> float | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(float | None | Unset, data)

    reported = _parse_reported(d.pop("reported", UNSET))

    def _parse_reported_fact_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    reported_fact_id = _parse_reported_fact_id(d.pop("reported_fact_id", UNSET))

    def _parse_formula(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    formula = _parse_formula(d.pop("formula", UNSET))

    source_fact_ids = cast(list[str], d.pop("source_fact_ids", UNSET))

    adjusted_metric = cls(
      adjusted=adjusted,
      fact_id=fact_id,
      element=element,
      name=name,
      reported=reported,
      reported_fact_id=reported_fact_id,
      formula=formula,
      source_fact_ids=source_fact_ids,
    )

    return adjusted_metric
