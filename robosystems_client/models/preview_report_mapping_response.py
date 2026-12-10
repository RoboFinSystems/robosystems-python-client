from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.mapping_period import MappingPeriod
  from ..models.mapping_rule_view import MappingRuleView
  from ..models.mapping_tie import MappingTie


T = TypeVar("T", bound="PreviewReportMappingResponse")


@_attrs_define
class PreviewReportMappingResponse:
  """A company's mapping as a reviewer reads it.

  Attributes:
      mapping_id (str): The mapping read.
      entity_id (str): The company it is for.
      target_taxonomy_id (str): The framework it maps into.
      version (int): Counts up each time the mapping is set.
      status (str): `draft` or `reviewed`.
      suggested_by (None | str | Unset): What drafted the mapping, when it said (e.g. `ai`).
      reviewed_by (None | str | Unset): Who reviewed this version.
      reviewed_at (None | str | Unset): When it was reviewed.
      review_note (None | str | Unset): What the reviewer wanted on record.
      periods (list[str] | Unset): The period ends shown, latest first.
      rules (list[MappingRuleView] | Unset): Each framework line and total in statement order: its value by period;
          for a line, the reported terms that fill it, each with its sign and its own value by period, and any note; for a
          total, what the framework computes it from.
      ties (list[MappingTie] | Unset): Totals the company reported that the framework also computes.
      by_period (list[MappingPeriod] | Unset): With a report: for each period shown, the checks of a dry run and the
          face values the mapping does not account for.
      problems (list[str] | Unset): What stops the latest period being relied on.
  """

  mapping_id: str
  entity_id: str
  target_taxonomy_id: str
  version: int
  status: str
  suggested_by: None | str | Unset = UNSET
  reviewed_by: None | str | Unset = UNSET
  reviewed_at: None | str | Unset = UNSET
  review_note: None | str | Unset = UNSET
  periods: list[str] | Unset = UNSET
  rules: list[MappingRuleView] | Unset = UNSET
  ties: list[MappingTie] | Unset = UNSET
  by_period: list[MappingPeriod] | Unset = UNSET
  problems: list[str] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    mapping_id = self.mapping_id

    entity_id = self.entity_id

    target_taxonomy_id = self.target_taxonomy_id

    version = self.version

    status = self.status

    suggested_by: None | str | Unset
    if isinstance(self.suggested_by, Unset):
      suggested_by = UNSET
    else:
      suggested_by = self.suggested_by

    reviewed_by: None | str | Unset
    if isinstance(self.reviewed_by, Unset):
      reviewed_by = UNSET
    else:
      reviewed_by = self.reviewed_by

    reviewed_at: None | str | Unset
    if isinstance(self.reviewed_at, Unset):
      reviewed_at = UNSET
    else:
      reviewed_at = self.reviewed_at

    review_note: None | str | Unset
    if isinstance(self.review_note, Unset):
      review_note = UNSET
    else:
      review_note = self.review_note

    periods: list[str] | Unset = UNSET
    if not isinstance(self.periods, Unset):
      periods = self.periods

    rules: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.rules, Unset):
      rules = []
      for rules_item_data in self.rules:
        rules_item = rules_item_data.to_dict()
        rules.append(rules_item)

    ties: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.ties, Unset):
      ties = []
      for ties_item_data in self.ties:
        ties_item = ties_item_data.to_dict()
        ties.append(ties_item)

    by_period: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.by_period, Unset):
      by_period = []
      for by_period_item_data in self.by_period:
        by_period_item = by_period_item_data.to_dict()
        by_period.append(by_period_item)

    problems: list[str] | Unset = UNSET
    if not isinstance(self.problems, Unset):
      problems = self.problems

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "mapping_id": mapping_id,
        "entity_id": entity_id,
        "target_taxonomy_id": target_taxonomy_id,
        "version": version,
        "status": status,
      }
    )
    if suggested_by is not UNSET:
      field_dict["suggested_by"] = suggested_by
    if reviewed_by is not UNSET:
      field_dict["reviewed_by"] = reviewed_by
    if reviewed_at is not UNSET:
      field_dict["reviewed_at"] = reviewed_at
    if review_note is not UNSET:
      field_dict["review_note"] = review_note
    if periods is not UNSET:
      field_dict["periods"] = periods
    if rules is not UNSET:
      field_dict["rules"] = rules
    if ties is not UNSET:
      field_dict["ties"] = ties
    if by_period is not UNSET:
      field_dict["by_period"] = by_period
    if problems is not UNSET:
      field_dict["problems"] = problems

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.mapping_period import MappingPeriod
    from ..models.mapping_rule_view import MappingRuleView
    from ..models.mapping_tie import MappingTie

    d = dict(src_dict)
    mapping_id = d.pop("mapping_id")

    entity_id = d.pop("entity_id")

    target_taxonomy_id = d.pop("target_taxonomy_id")

    version = d.pop("version")

    status = d.pop("status")

    def _parse_suggested_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    suggested_by = _parse_suggested_by(d.pop("suggested_by", UNSET))

    def _parse_reviewed_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    reviewed_by = _parse_reviewed_by(d.pop("reviewed_by", UNSET))

    def _parse_reviewed_at(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    reviewed_at = _parse_reviewed_at(d.pop("reviewed_at", UNSET))

    def _parse_review_note(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    review_note = _parse_review_note(d.pop("review_note", UNSET))

    periods = cast(list[str], d.pop("periods", UNSET))

    _rules = d.pop("rules", UNSET)
    rules: list[MappingRuleView] | Unset = UNSET
    if _rules is not UNSET:
      rules = []
      for rules_item_data in _rules:
        rules_item = MappingRuleView.from_dict(rules_item_data)

        rules.append(rules_item)

    _ties = d.pop("ties", UNSET)
    ties: list[MappingTie] | Unset = UNSET
    if _ties is not UNSET:
      ties = []
      for ties_item_data in _ties:
        ties_item = MappingTie.from_dict(ties_item_data)

        ties.append(ties_item)

    _by_period = d.pop("by_period", UNSET)
    by_period: list[MappingPeriod] | Unset = UNSET
    if _by_period is not UNSET:
      by_period = []
      for by_period_item_data in _by_period:
        by_period_item = MappingPeriod.from_dict(by_period_item_data)

        by_period.append(by_period_item)

    problems = cast(list[str], d.pop("problems", UNSET))

    preview_report_mapping_response = cls(
      mapping_id=mapping_id,
      entity_id=entity_id,
      target_taxonomy_id=target_taxonomy_id,
      version=version,
      status=status,
      suggested_by=suggested_by,
      reviewed_by=reviewed_by,
      reviewed_at=reviewed_at,
      review_note=review_note,
      periods=periods,
      rules=rules,
      ties=ties,
      by_period=by_period,
      problems=problems,
    )

    preview_report_mapping_response.additional_properties = d
    return preview_report_mapping_response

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
