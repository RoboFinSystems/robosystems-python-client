from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.surface_limits_counted_per import SurfaceLimitsCountedPer

T = TypeVar("T", bound="SurfaceLimits")


@_attrs_define
class SurfaceLimits:
  """What one way of querying the graph allows.

  Attributes:
      requests_per_minute (int): Requests allowed in each one-minute window
      counted_per (SurfaceLimitsCountedPer): Who shares the request budget: `graph` is everyone on the graph and its
          subgraphs together, `user` is each user across all their graphs
      max_rows (int): Rows one query returns, when not streamed, before it is cut
      timeout_seconds (int): Longest one query may run before it is stopped, in seconds
  """

  requests_per_minute: int
  counted_per: SurfaceLimitsCountedPer
  max_rows: int
  timeout_seconds: int
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    requests_per_minute = self.requests_per_minute

    counted_per = self.counted_per.value

    max_rows = self.max_rows

    timeout_seconds = self.timeout_seconds

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "requests_per_minute": requests_per_minute,
        "counted_per": counted_per,
        "max_rows": max_rows,
        "timeout_seconds": timeout_seconds,
      }
    )

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    requests_per_minute = d.pop("requests_per_minute")

    counted_per = SurfaceLimitsCountedPer(d.pop("counted_per"))

    max_rows = d.pop("max_rows")

    timeout_seconds = d.pop("timeout_seconds")

    surface_limits = cls(
      requests_per_minute=requests_per_minute,
      counted_per=counted_per,
      max_rows=max_rows,
      timeout_seconds=timeout_seconds,
    )

    surface_limits.additional_properties = d
    return surface_limits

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
