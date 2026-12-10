from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.mapping_rule import MappingRule
  from ..models.mapping_tie import MappingTie


T = TypeVar("T", bound="SetReportMappingRequest")


@_attrs_define
class SetReportMappingRequest:
  """CQRS body for `POST /operations/set-report-mapping`.

  Attributes:
      entity_id (str): The company the mapping is for.
      target_taxonomy_id (str): The framework it maps into.
      rules (list[MappingRule]):
      ties (list[MappingTie] | Unset):
      suggested_by (None | str | Unset): Who or what proposed the mapping.
  """

  entity_id: str
  target_taxonomy_id: str
  rules: list[MappingRule]
  ties: list[MappingTie] | Unset = UNSET
  suggested_by: None | str | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    entity_id = self.entity_id

    target_taxonomy_id = self.target_taxonomy_id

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

    suggested_by: None | str | Unset
    if isinstance(self.suggested_by, Unset):
      suggested_by = UNSET
    else:
      suggested_by = self.suggested_by

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "entity_id": entity_id,
        "target_taxonomy_id": target_taxonomy_id,
        "rules": rules,
      }
    )
    if ties is not UNSET:
      field_dict["ties"] = ties
    if suggested_by is not UNSET:
      field_dict["suggested_by"] = suggested_by

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.mapping_rule import MappingRule
    from ..models.mapping_tie import MappingTie

    d = dict(src_dict)
    entity_id = d.pop("entity_id")

    target_taxonomy_id = d.pop("target_taxonomy_id")

    rules = []
    _rules = d.pop("rules")
    for rules_item_data in _rules:
      rules_item = MappingRule.from_dict(rules_item_data)

      rules.append(rules_item)

    _ties = d.pop("ties", UNSET)
    ties: list[MappingTie] | Unset = UNSET
    if _ties is not UNSET:
      ties = []
      for ties_item_data in _ties:
        ties_item = MappingTie.from_dict(ties_item_data)

        ties.append(ties_item)

    def _parse_suggested_by(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    suggested_by = _parse_suggested_by(d.pop("suggested_by", UNSET))

    set_report_mapping_request = cls(
      entity_id=entity_id,
      target_taxonomy_id=target_taxonomy_id,
      rules=rules,
      ties=ties,
      suggested_by=suggested_by,
    )

    set_report_mapping_request.additional_properties = d
    return set_report_mapping_request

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
