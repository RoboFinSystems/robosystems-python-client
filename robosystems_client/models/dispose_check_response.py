from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.disposition_entry import DispositionEntry
  from ..models.failing_check import FailingCheck


T = TypeVar("T", bound="DisposeCheckResponse")


@_attrs_define
class DisposeCheckResponse:
  """A received report's failing totals and what stands on each.

  Attributes:
      report_id (str): The received report.
      entity_id (str): The company.
      disposition_id (None | str | Unset): The disposition this call recorded, when it did.
      checks (list[FailingCheck] | Unset): Each failing check of the report: the total, its section, the difference by
          period, the disposition standing on it, and whether that was judged on the difference the report shows now
          (`holds`).
      failing (int | Unset): Totals that do not foot. Default: 0.
      disposed (int | Unset): Failing checks with a disposition that holds. Default: 0.
      accepted (int | Unset): Failing checks whose holding disposition a person has accepted. Default: 0.
      dispositions (list[DispositionEntry] | Unset): Every disposition recorded for the company, those replaced
          included.
  """

  report_id: str
  entity_id: str
  disposition_id: None | str | Unset = UNSET
  checks: list[FailingCheck] | Unset = UNSET
  failing: int | Unset = 0
  disposed: int | Unset = 0
  accepted: int | Unset = 0
  dispositions: list[DispositionEntry] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    report_id = self.report_id

    entity_id = self.entity_id

    disposition_id: None | str | Unset
    if isinstance(self.disposition_id, Unset):
      disposition_id = UNSET
    else:
      disposition_id = self.disposition_id

    checks: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.checks, Unset):
      checks = []
      for checks_item_data in self.checks:
        checks_item = checks_item_data.to_dict()
        checks.append(checks_item)

    failing = self.failing

    disposed = self.disposed

    accepted = self.accepted

    dispositions: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.dispositions, Unset):
      dispositions = []
      for dispositions_item_data in self.dispositions:
        dispositions_item = dispositions_item_data.to_dict()
        dispositions.append(dispositions_item)

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "report_id": report_id,
        "entity_id": entity_id,
      }
    )
    if disposition_id is not UNSET:
      field_dict["disposition_id"] = disposition_id
    if checks is not UNSET:
      field_dict["checks"] = checks
    if failing is not UNSET:
      field_dict["failing"] = failing
    if disposed is not UNSET:
      field_dict["disposed"] = disposed
    if accepted is not UNSET:
      field_dict["accepted"] = accepted
    if dispositions is not UNSET:
      field_dict["dispositions"] = dispositions

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.disposition_entry import DispositionEntry
    from ..models.failing_check import FailingCheck

    d = dict(src_dict)
    report_id = d.pop("report_id")

    entity_id = d.pop("entity_id")

    def _parse_disposition_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    disposition_id = _parse_disposition_id(d.pop("disposition_id", UNSET))

    _checks = d.pop("checks", UNSET)
    checks: list[FailingCheck] | Unset = UNSET
    if _checks is not UNSET:
      checks = []
      for checks_item_data in _checks:
        checks_item = FailingCheck.from_dict(checks_item_data)

        checks.append(checks_item)

    failing = d.pop("failing", UNSET)

    disposed = d.pop("disposed", UNSET)

    accepted = d.pop("accepted", UNSET)

    _dispositions = d.pop("dispositions", UNSET)
    dispositions: list[DispositionEntry] | Unset = UNSET
    if _dispositions is not UNSET:
      dispositions = []
      for dispositions_item_data in _dispositions:
        dispositions_item = DispositionEntry.from_dict(dispositions_item_data)

        dispositions.append(dispositions_item)

    dispose_check_response = cls(
      report_id=report_id,
      entity_id=entity_id,
      disposition_id=disposition_id,
      checks=checks,
      failing=failing,
      disposed=disposed,
      accepted=accepted,
      dispositions=dispositions,
    )

    dispose_check_response.additional_properties = d
    return dispose_check_response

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
