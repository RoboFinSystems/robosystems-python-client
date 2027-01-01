from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.update_event_block_request_event_action_type_0 import (
  UpdateEventBlockRequestEventActionType0,
)
from ..models.update_event_block_request_transition_to_type_0 import (
  UpdateEventBlockRequestTransitionToType0,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.discharge_allocation import DischargeAllocation
  from ..models.update_event_block_request_metadata_patch import (
    UpdateEventBlockRequestMetadataPatch,
  )


T = TypeVar("T", bound="UpdateEventBlockRequest")


@_attrs_define
class UpdateEventBlockRequest:
  """Status transitions and field corrections for an event block.

  All fields except event_id are optional — only supplied fields are updated.

      Attributes:
          event_id (str): Target event ID.
          transition_to (None | Unset | UpdateEventBlockRequestTransitionToType0): Status transition. Valid moves depend
              on current status: captured → classified | committed | voided | superseded; classified → committed | pending |
              fulfilled | voided | superseded; committed → pending | fulfilled | voided | superseded; pending → fulfilled |
              voided | superseded; fulfilled → voided | superseded. A retraction (voided, superseded) is final and is refused
              from any status once the event's ledger rows have posted or it has published to QuickBooks — reverse the posted
              entries instead. captured → classified records an account choice without posting (bank-feed lines: patch
              classified_element_id, or accept_suggestion: true, in the same call); the later commit fires the handler. Note:
              classified and fulfilled are otherwise set by handlers, not by callers, but the transition is allowed for
              corrections.
          superseded_by_id (None | str | Unset): New event id that replaces this one. Required when
              transition_to='superseded'.
          description (None | str | Unset): Replacement free-text summary. Unset = unchanged; pass an empty string to
              clear.
          effective_at (datetime.datetime | None | Unset): New accounting recognition date. Unset = unchanged. Useful when
              an event was captured against the wrong period.
          due_date (datetime.date | None | Unset): New due date of an obligation (an `invoice_issued` or a
              `bill_received`), such as an extension granted. Unset = unchanged. It moves no ledger row, so it is accepted in
              a closed period.
          metadata_patch (UpdateEventBlockRequestMetadataPatch | Unset): Key-value pairs merged into existing metadata
              (additive patch, not replace).
          event_action (None | Unset | UpdateEventBlockRequestEventActionType0): Set or correct the canonical action verb.
              Unset = unchanged. Useful when an adapter improvement makes a previously-NULL verb fillable, or when
              reclassifying after the fact.
          obligated_by_event_id (None | str | Unset): Set/update the forward-materialization link.
          discharges_event_id (None | str | Unset): Set the settlement link: the one invoice or bill this payment settles,
              at its full amount; an empty string clears it. Replaces any `discharge_allocations`. Checked as they are, and
              refused on an event with no `amount`.
          discharge_allocations (list[DischargeAllocation] | None | Unset): What this payment settles, document by
              document: one row per invoice or bill with the positive cents applied to it, together at most the payment's
              amount (the rest is unapplied). Replaces any held; an empty list clears them, and the settlement link becomes
              the first row's. Each must be an obligation of this event's entity, not voided: an invoice for money in, a bill
              for money out; a journal entry, which moves no cash, may settle either (bills converted into a note). Once
              posted, the payment must post at least what it settles to the accounts those documents stand on. A person
              chooses them; the open items a bank line may settle are `list-discharge-candidates` over MCP and
              `dischargeCandidates` over GraphQL.
          document_id (None | str | Unset): Set or replace the stored document the event rests on; an empty string
              detaches it. Must be a document on this graph. Unset = unchanged.
          source_retracted (bool | Unset): With `transition_to: voided`, for an event from the external ledger that keeps
              the entity's books: the source no longer holds this record, so its posted entries are taken out of the books and
              the event is voided, in an open period. Refused for any other event. Default: False.
  """

  event_id: str
  transition_to: None | Unset | UpdateEventBlockRequestTransitionToType0 = UNSET
  superseded_by_id: None | str | Unset = UNSET
  description: None | str | Unset = UNSET
  effective_at: datetime.datetime | None | Unset = UNSET
  due_date: datetime.date | None | Unset = UNSET
  metadata_patch: UpdateEventBlockRequestMetadataPatch | Unset = UNSET
  event_action: None | Unset | UpdateEventBlockRequestEventActionType0 = UNSET
  obligated_by_event_id: None | str | Unset = UNSET
  discharges_event_id: None | str | Unset = UNSET
  discharge_allocations: list[DischargeAllocation] | None | Unset = UNSET
  document_id: None | str | Unset = UNSET
  source_retracted: bool | Unset = False
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    event_id = self.event_id

    transition_to: None | str | Unset
    if isinstance(self.transition_to, Unset):
      transition_to = UNSET
    elif isinstance(self.transition_to, UpdateEventBlockRequestTransitionToType0):
      transition_to = self.transition_to.value
    else:
      transition_to = self.transition_to

    superseded_by_id: None | str | Unset
    if isinstance(self.superseded_by_id, Unset):
      superseded_by_id = UNSET
    else:
      superseded_by_id = self.superseded_by_id

    description: None | str | Unset
    if isinstance(self.description, Unset):
      description = UNSET
    else:
      description = self.description

    effective_at: None | str | Unset
    if isinstance(self.effective_at, Unset):
      effective_at = UNSET
    elif isinstance(self.effective_at, datetime.datetime):
      effective_at = self.effective_at.isoformat()
    else:
      effective_at = self.effective_at

    due_date: None | str | Unset
    if isinstance(self.due_date, Unset):
      due_date = UNSET
    elif isinstance(self.due_date, datetime.date):
      due_date = self.due_date.isoformat()
    else:
      due_date = self.due_date

    metadata_patch: dict[str, Any] | Unset = UNSET
    if not isinstance(self.metadata_patch, Unset):
      metadata_patch = self.metadata_patch.to_dict()

    event_action: None | str | Unset
    if isinstance(self.event_action, Unset):
      event_action = UNSET
    elif isinstance(self.event_action, UpdateEventBlockRequestEventActionType0):
      event_action = self.event_action.value
    else:
      event_action = self.event_action

    obligated_by_event_id: None | str | Unset
    if isinstance(self.obligated_by_event_id, Unset):
      obligated_by_event_id = UNSET
    else:
      obligated_by_event_id = self.obligated_by_event_id

    discharges_event_id: None | str | Unset
    if isinstance(self.discharges_event_id, Unset):
      discharges_event_id = UNSET
    else:
      discharges_event_id = self.discharges_event_id

    discharge_allocations: list[dict[str, Any]] | None | Unset
    if isinstance(self.discharge_allocations, Unset):
      discharge_allocations = UNSET
    elif isinstance(self.discharge_allocations, list):
      discharge_allocations = []
      for discharge_allocations_type_0_item_data in self.discharge_allocations:
        discharge_allocations_type_0_item = (
          discharge_allocations_type_0_item_data.to_dict()
        )
        discharge_allocations.append(discharge_allocations_type_0_item)

    else:
      discharge_allocations = self.discharge_allocations

    document_id: None | str | Unset
    if isinstance(self.document_id, Unset):
      document_id = UNSET
    else:
      document_id = self.document_id

    source_retracted = self.source_retracted

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "event_id": event_id,
      }
    )
    if transition_to is not UNSET:
      field_dict["transition_to"] = transition_to
    if superseded_by_id is not UNSET:
      field_dict["superseded_by_id"] = superseded_by_id
    if description is not UNSET:
      field_dict["description"] = description
    if effective_at is not UNSET:
      field_dict["effective_at"] = effective_at
    if due_date is not UNSET:
      field_dict["due_date"] = due_date
    if metadata_patch is not UNSET:
      field_dict["metadata_patch"] = metadata_patch
    if event_action is not UNSET:
      field_dict["event_action"] = event_action
    if obligated_by_event_id is not UNSET:
      field_dict["obligated_by_event_id"] = obligated_by_event_id
    if discharges_event_id is not UNSET:
      field_dict["discharges_event_id"] = discharges_event_id
    if discharge_allocations is not UNSET:
      field_dict["discharge_allocations"] = discharge_allocations
    if document_id is not UNSET:
      field_dict["document_id"] = document_id
    if source_retracted is not UNSET:
      field_dict["source_retracted"] = source_retracted

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.discharge_allocation import DischargeAllocation
    from ..models.update_event_block_request_metadata_patch import (
      UpdateEventBlockRequestMetadataPatch,
    )

    d = dict(src_dict)
    event_id = d.pop("event_id")

    def _parse_transition_to(
      data: object,
    ) -> None | Unset | UpdateEventBlockRequestTransitionToType0:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        transition_to_type_0 = UpdateEventBlockRequestTransitionToType0(data)

        return transition_to_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(None | Unset | UpdateEventBlockRequestTransitionToType0, data)

    transition_to = _parse_transition_to(d.pop("transition_to", UNSET))

    def _parse_superseded_by_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    superseded_by_id = _parse_superseded_by_id(d.pop("superseded_by_id", UNSET))

    def _parse_description(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    description = _parse_description(d.pop("description", UNSET))

    def _parse_effective_at(data: object) -> datetime.datetime | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        effective_at_type_0 = datetime.datetime.fromisoformat(data)

        return effective_at_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(datetime.datetime | None | Unset, data)

    effective_at = _parse_effective_at(d.pop("effective_at", UNSET))

    def _parse_due_date(data: object) -> datetime.date | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        due_date_type_0 = datetime.date.fromisoformat(data)

        return due_date_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(datetime.date | None | Unset, data)

    due_date = _parse_due_date(d.pop("due_date", UNSET))

    _metadata_patch = d.pop("metadata_patch", UNSET)
    metadata_patch: UpdateEventBlockRequestMetadataPatch | Unset
    if isinstance(_metadata_patch, Unset):
      metadata_patch = UNSET
    else:
      metadata_patch = UpdateEventBlockRequestMetadataPatch.from_dict(_metadata_patch)

    def _parse_event_action(
      data: object,
    ) -> None | Unset | UpdateEventBlockRequestEventActionType0:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        event_action_type_0 = UpdateEventBlockRequestEventActionType0(data)

        return event_action_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(None | Unset | UpdateEventBlockRequestEventActionType0, data)

    event_action = _parse_event_action(d.pop("event_action", UNSET))

    def _parse_obligated_by_event_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    obligated_by_event_id = _parse_obligated_by_event_id(
      d.pop("obligated_by_event_id", UNSET)
    )

    def _parse_discharges_event_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    discharges_event_id = _parse_discharges_event_id(
      d.pop("discharges_event_id", UNSET)
    )

    def _parse_discharge_allocations(
      data: object,
    ) -> list[DischargeAllocation] | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, list):
          raise TypeError()
        discharge_allocations_type_0 = []
        _discharge_allocations_type_0 = data
        for discharge_allocations_type_0_item_data in _discharge_allocations_type_0:
          discharge_allocations_type_0_item = DischargeAllocation.from_dict(
            discharge_allocations_type_0_item_data
          )

          discharge_allocations_type_0.append(discharge_allocations_type_0_item)

        return discharge_allocations_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(list[DischargeAllocation] | None | Unset, data)

    discharge_allocations = _parse_discharge_allocations(
      d.pop("discharge_allocations", UNSET)
    )

    def _parse_document_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    document_id = _parse_document_id(d.pop("document_id", UNSET))

    source_retracted = d.pop("source_retracted", UNSET)

    update_event_block_request = cls(
      event_id=event_id,
      transition_to=transition_to,
      superseded_by_id=superseded_by_id,
      description=description,
      effective_at=effective_at,
      due_date=due_date,
      metadata_patch=metadata_patch,
      event_action=event_action,
      obligated_by_event_id=obligated_by_event_id,
      discharges_event_id=discharges_event_id,
      discharge_allocations=discharge_allocations,
      document_id=document_id,
      source_retracted=source_retracted,
    )

    update_event_block_request.additional_properties = d
    return update_event_block_request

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
