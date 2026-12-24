from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.report_mapping_ref import ReportMappingRef


T = TypeVar("T", bound="ReportMappingResponse")


@_attrs_define
class ReportMappingResponse:
  """
  Attributes:
      mapping_id (str): Pass it to `standardize-report`.
      entity_id (str):
      target_taxonomy_id (str):
      version (int): Counts up each time the mapping is set.
      status (str): Always `draft`: a new version is unreviewed until a person reviews it.
      rule_count (int):
      arc_count (int):
      replaced (list[ReportMappingRef] | Unset): The company's earlier mapping for the framework, which this one
          replaced, with the review it carried. Empty for a first mapping.
  """

  mapping_id: str
  entity_id: str
  target_taxonomy_id: str
  version: int
  status: str
  rule_count: int
  arc_count: int
  replaced: list[ReportMappingRef] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    mapping_id = self.mapping_id

    entity_id = self.entity_id

    target_taxonomy_id = self.target_taxonomy_id

    version = self.version

    status = self.status

    rule_count = self.rule_count

    arc_count = self.arc_count

    replaced: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.replaced, Unset):
      replaced = []
      for replaced_item_data in self.replaced:
        replaced_item = replaced_item_data.to_dict()
        replaced.append(replaced_item)

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "mapping_id": mapping_id,
        "entity_id": entity_id,
        "target_taxonomy_id": target_taxonomy_id,
        "version": version,
        "status": status,
        "rule_count": rule_count,
        "arc_count": arc_count,
      }
    )
    if replaced is not UNSET:
      field_dict["replaced"] = replaced

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.report_mapping_ref import ReportMappingRef

    d = dict(src_dict)
    mapping_id = d.pop("mapping_id")

    entity_id = d.pop("entity_id")

    target_taxonomy_id = d.pop("target_taxonomy_id")

    version = d.pop("version")

    status = d.pop("status")

    rule_count = d.pop("rule_count")

    arc_count = d.pop("arc_count")

    _replaced = d.pop("replaced", UNSET)
    replaced: list[ReportMappingRef] | Unset = UNSET
    if _replaced is not UNSET:
      replaced = []
      for replaced_item_data in _replaced:
        replaced_item = ReportMappingRef.from_dict(replaced_item_data)

        replaced.append(replaced_item)

    report_mapping_response = cls(
      mapping_id=mapping_id,
      entity_id=entity_id,
      target_taxonomy_id=target_taxonomy_id,
      version=version,
      status=status,
      rule_count=rule_count,
      arc_count=arc_count,
      replaced=replaced,
    )

    report_mapping_response.additional_properties = d
    return report_mapping_response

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
