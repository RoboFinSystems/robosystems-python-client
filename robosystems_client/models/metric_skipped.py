from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="MetricSkipped")


@_attrs_define
class MetricSkipped:
  """A metric that could not be computed for a period.

  Attributes:
      rule_id (str): The rule that was skipped.
      reason (str): Why it was skipped.
      element_qname (None | str | Unset): The metric's qname.
      missing (list[str] | Unset): The inputs with no value for the period.
  """

  rule_id: str
  reason: str
  element_qname: None | str | Unset = UNSET
  missing: list[str] | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    rule_id = self.rule_id

    reason = self.reason

    element_qname: None | str | Unset
    if isinstance(self.element_qname, Unset):
      element_qname = UNSET
    else:
      element_qname = self.element_qname

    missing: list[str] | Unset = UNSET
    if not isinstance(self.missing, Unset):
      missing = self.missing

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "rule_id": rule_id,
        "reason": reason,
      }
    )
    if element_qname is not UNSET:
      field_dict["element_qname"] = element_qname
    if missing is not UNSET:
      field_dict["missing"] = missing

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    d = dict(src_dict)
    rule_id = d.pop("rule_id")

    reason = d.pop("reason")

    def _parse_element_qname(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    element_qname = _parse_element_qname(d.pop("element_qname", UNSET))

    missing = cast(list[str], d.pop("missing", UNSET))

    metric_skipped = cls(
      rule_id=rule_id,
      reason=reason,
      element_qname=element_qname,
      missing=missing,
    )

    return metric_skipped
