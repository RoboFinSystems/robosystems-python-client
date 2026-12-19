from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="MetricObservation")


@_attrs_define
class MetricObservation:
  """One externally-observed value in an `assert-metrics` request.

  Attributes:
      qname (str): Metric element qname (e.g. rsx:GithubStars). Must resolve to a concept on the structure's
          presentation catalog.
      value (float): Observed value.
      unit (None | str | Unset): The observation's unit of measure. Omit it for the default the concept's item type
          implies (USD for monetary, pure otherwise). The item type bounds what is accepted: a monetary concept takes an
          ISO 4217 code (EUR), shares takes xbrli:shares, a ratio, percent or multiple takes xbrli:pure, and a count
          (integer or decimal) takes xbrli:pure, a measure under your own extension prefix (rsx:Star), a Unit Type
          Registry measure, or one measure divided by another (USD/rsx:Signup).
  """

  qname: str
  value: float
  unit: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    qname = self.qname

    value = self.value

    unit: None | str | Unset
    if isinstance(self.unit, Unset):
      unit = UNSET
    else:
      unit = self.unit

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "qname": qname,
        "value": value,
      }
    )
    if unit is not UNSET:
      field_dict["unit"] = unit

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    qname = d.pop("qname")

    value = d.pop("value")

    def _parse_unit(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    unit = _parse_unit(d.pop("unit", UNSET))

    metric_observation = cls(
      qname=qname,
      value=value,
      unit=unit,
    )

    metric_observation.additional_properties = d
    return metric_observation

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
