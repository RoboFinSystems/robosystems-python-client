from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.standardization_check import StandardizationCheck
  from ..models.unaccounted_value import UnaccountedValue


T = TypeVar("T", bound="MappingPeriod")


@_attrs_define
class MappingPeriod:
  """One period of a mapping read against a report.

  Attributes:
      period_end (str): The period's last day.
      checks (list[StandardizationCheck] | Unset): The checks of a dry run for the period.
      left (list[UnaccountedValue] | Unset): Face values the mapping does not account for.
  """

  period_end: str
  checks: list[StandardizationCheck] | Unset = UNSET
  left: list[UnaccountedValue] | Unset = UNSET

  def to_dict(self) -> dict[str, Any]:
    period_end = self.period_end

    checks: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.checks, Unset):
      checks = []
      for checks_item_data in self.checks:
        checks_item = checks_item_data.to_dict()
        checks.append(checks_item)

    left: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.left, Unset):
      left = []
      for left_item_data in self.left:
        left_item = left_item_data.to_dict()
        left.append(left_item)

    field_dict: dict[str, Any] = {}

    field_dict.update(
      {
        "period_end": period_end,
      }
    )
    if checks is not UNSET:
      field_dict["checks"] = checks
    if left is not UNSET:
      field_dict["left"] = left

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.standardization_check import StandardizationCheck
    from ..models.unaccounted_value import UnaccountedValue

    d = dict(src_dict)
    period_end = d.pop("period_end")

    _checks = d.pop("checks", UNSET)
    checks: list[StandardizationCheck] | Unset = UNSET
    if _checks is not UNSET:
      checks = []
      for checks_item_data in _checks:
        checks_item = StandardizationCheck.from_dict(checks_item_data)

        checks.append(checks_item)

    _left = d.pop("left", UNSET)
    left: list[UnaccountedValue] | Unset = UNSET
    if _left is not UNSET:
      left = []
      for left_item_data in _left:
        left_item = UnaccountedValue.from_dict(left_item_data)

        left.append(left_item)

    mapping_period = cls(
      period_end=period_end,
      checks=checks,
      left=left,
    )

    return mapping_period
