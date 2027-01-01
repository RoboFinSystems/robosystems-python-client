from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.create_event_block_request_event_action_type_0 import (
  CreateEventBlockRequestEventActionType0,
)
from ..models.create_event_block_request_event_category import (
  CreateEventBlockRequestEventCategory,
)
from ..models.create_event_block_request_event_class import (
  CreateEventBlockRequestEventClass,
)
from ..models.create_event_block_request_resource_type_type_0 import (
  CreateEventBlockRequestResourceTypeType0,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.create_event_block_request_metadata import (
    CreateEventBlockRequestMetadata,
  )


T = TypeVar("T", bound="CreateEventBlockRequest")


@_attrs_define
class CreateEventBlockRequest:
  """Write surface for a single business event.

  Attributes:
      event_type (str): Open vocabulary: 'invoice_issued' | 'contract_signed' | 'bank_transaction' | ...
      event_category (CreateEventBlockRequestEventCategory): REA classification. Economic categories (sales, purchase,
          financing, payroll, treasury, adjustment, recognition, other) require event_class='economic'. Support categories
          (control, approval, reconciliation, inquiry) require event_class='support'. The DB CHECK rejects mismatched
          pairings.
      occurred_at (datetime.datetime): When the event happened in the real world
      source (str): 'manual' | 'system' | 'schedule', a connected provider name (e.g. 'quickbooks'), or a source_name
          registered via an 'external' connection. Validated against the graph's registered connections.
      entity_id (None | str | Unset): The entity whose books the event lands in, by id; every GL row its handler
          writes follows it. Omit for the group parent.
      event_class (CreateEventBlockRequestEventClass | Unset): REA event class. 'economic' events change resources and
          drive GL postings; 'support' events are audit-trail / value-chain primitives (typically captured with
          apply_handlers=False). Default: CreateEventBlockRequestEventClass.ECONOMIC.
      event_action (CreateEventBlockRequestEventActionType0 | None | Unset): Canonical action verb refining
          `event_category`. Disambiguates concepts ERPs collapse: `transferAllRights` (ownership transfer, no physical
          movement) vs `transferCustody` (physical only, no rights transfer) — load-bearing for consignment, drop-
          shipping, marketplace settlement, escrow. Optional; null is valid for legacy events and during adapter rollout.
      agent_id (None | str | Unset): ID of the counterparty agent (customer, vendor, employee, lender) involved in the
          event. `null` for internal-only events.
      resource_type (CreateEventBlockRequestResourceTypeType0 | None | Unset): REA resource kind being exchanged. One
          of: `goods`, `services`, `money`, `right`, `obligation`, `information`, `labor`.
      resource_element_id (None | str | Unset): ID of the specific element being exchanged, when known (e.g. the cash
          account for a treasury movement, the inventory item for a sale).
      effective_at (datetime.datetime | None | Unset): Accounting recognition date, if different from occurred_at
      due_date (datetime.date | None | Unset): When an obligation falls due: an `invoice_issued` or a `bill_received`.
          Give it, or `terms_days`; with neither, the obligation is due on receipt. Refused on any other event type.
      terms_days (int | None | Unset): Net terms in days from `occurred_at` (30 for net 30), in place of `due_date`.
          Only on an `invoice_issued` or a `bill_received`.
      external_id (None | str | Unset): Source-system dedup key. (source, external_id) is enforced unique when
          external_id is provided, so retries from external adapters are idempotent at the DB level.
      external_url (None | str | Unset): Deep link back to source-system record
      source_version (int | None | Unset): The source's revision of this record: a number that only grows, such as a
          revision counter or a last-modified timestamp. It matters for a `journal_entry_recorded` event from the external
          ledger that keeps the entity's books (a connection registered with `ledger`): sending the same `external_id`
          again with a higher version replaces the entry in the books, in an open period. An equal or lower version, or
          none, is the 409 of a repeat delivery. From any other source it is stored and has no effect.
      amount (int | None | Unset): Economic value of the event in **cents** of `currency`, signed. Sign convention
          follows the perspective of the entity that owns the graph: inflows positive, outflows negative. `null` for non-
          economic events (e.g. `event_class='support'`).
      currency (str | Unset): ISO 4217 currency code for `amount`. Default: 'USD'.
      description (None | str | Unset): Free-text human-readable summary of the event.
      metadata (CreateEventBlockRequestMetadata | Unset): Free-form payload, opaque to the event surface. When
          `apply_handlers=True`, the matched handler's metadata schema validates this dict — required keys depend on the
          handler registered for `event_type`. Use `preview-event-block` to discover the expected shape without writing.
      dimension_ids (list[str] | Unset): Management dimension members tagging this event (department, class, location,
          project), one per axis. Every line its handler writes carries them on the axes the line does not tag itself.
      obligated_by_event_id (None | str | Unset): Forward-materialization link: the event that scheduled or obligated
          this one (e.g. depreciation entries point at the asset_acquired event).
      discharges_event_id (None | str | Unset): Settlement link: the obligation this event discharges (e.g.
          cash_received pointing at the originating sale_invoiced). Needs an `amount`, and the entry must post at least
          that much to the account the invoice or bill stands on.
      document_id (None | str | Unset): The stored document this event rests on, as evidence: the invoice PDF, the
          vendor bill, the receipt photo (upload it with create-document-upload and complete-document-upload). Must be a
          document on this graph. While the event is live, the document cannot be deleted.
      apply_handlers (bool | Unset): When True, resolves the event_type to a handler (Python registry first, then DSL)
          and fires it atomically with event creation. Default: False.
  """

  event_type: str
  event_category: CreateEventBlockRequestEventCategory
  occurred_at: datetime.datetime
  source: str
  entity_id: None | str | Unset = UNSET
  event_class: CreateEventBlockRequestEventClass | Unset = (
    CreateEventBlockRequestEventClass.ECONOMIC
  )
  event_action: CreateEventBlockRequestEventActionType0 | None | Unset = UNSET
  agent_id: None | str | Unset = UNSET
  resource_type: CreateEventBlockRequestResourceTypeType0 | None | Unset = UNSET
  resource_element_id: None | str | Unset = UNSET
  effective_at: datetime.datetime | None | Unset = UNSET
  due_date: datetime.date | None | Unset = UNSET
  terms_days: int | None | Unset = UNSET
  external_id: None | str | Unset = UNSET
  external_url: None | str | Unset = UNSET
  source_version: int | None | Unset = UNSET
  amount: int | None | Unset = UNSET
  currency: str | Unset = "USD"
  description: None | str | Unset = UNSET
  metadata: CreateEventBlockRequestMetadata | Unset = UNSET
  dimension_ids: list[str] | Unset = UNSET
  obligated_by_event_id: None | str | Unset = UNSET
  discharges_event_id: None | str | Unset = UNSET
  document_id: None | str | Unset = UNSET
  apply_handlers: bool | Unset = False
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    event_type = self.event_type

    event_category = self.event_category.value

    occurred_at = self.occurred_at.isoformat()

    source = self.source

    entity_id: None | str | Unset
    if isinstance(self.entity_id, Unset):
      entity_id = UNSET
    else:
      entity_id = self.entity_id

    event_class: str | Unset = UNSET
    if not isinstance(self.event_class, Unset):
      event_class = self.event_class.value

    event_action: None | str | Unset
    if isinstance(self.event_action, Unset):
      event_action = UNSET
    elif isinstance(self.event_action, CreateEventBlockRequestEventActionType0):
      event_action = self.event_action.value
    else:
      event_action = self.event_action

    agent_id: None | str | Unset
    if isinstance(self.agent_id, Unset):
      agent_id = UNSET
    else:
      agent_id = self.agent_id

    resource_type: None | str | Unset
    if isinstance(self.resource_type, Unset):
      resource_type = UNSET
    elif isinstance(self.resource_type, CreateEventBlockRequestResourceTypeType0):
      resource_type = self.resource_type.value
    else:
      resource_type = self.resource_type

    resource_element_id: None | str | Unset
    if isinstance(self.resource_element_id, Unset):
      resource_element_id = UNSET
    else:
      resource_element_id = self.resource_element_id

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

    terms_days: int | None | Unset
    if isinstance(self.terms_days, Unset):
      terms_days = UNSET
    else:
      terms_days = self.terms_days

    external_id: None | str | Unset
    if isinstance(self.external_id, Unset):
      external_id = UNSET
    else:
      external_id = self.external_id

    external_url: None | str | Unset
    if isinstance(self.external_url, Unset):
      external_url = UNSET
    else:
      external_url = self.external_url

    source_version: int | None | Unset
    if isinstance(self.source_version, Unset):
      source_version = UNSET
    else:
      source_version = self.source_version

    amount: int | None | Unset
    if isinstance(self.amount, Unset):
      amount = UNSET
    else:
      amount = self.amount

    currency = self.currency

    description: None | str | Unset
    if isinstance(self.description, Unset):
      description = UNSET
    else:
      description = self.description

    metadata: dict[str, Any] | Unset = UNSET
    if not isinstance(self.metadata, Unset):
      metadata = self.metadata.to_dict()

    dimension_ids: list[str] | Unset = UNSET
    if not isinstance(self.dimension_ids, Unset):
      dimension_ids = self.dimension_ids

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

    document_id: None | str | Unset
    if isinstance(self.document_id, Unset):
      document_id = UNSET
    else:
      document_id = self.document_id

    apply_handlers = self.apply_handlers

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "event_type": event_type,
        "event_category": event_category,
        "occurred_at": occurred_at,
        "source": source,
      }
    )
    if entity_id is not UNSET:
      field_dict["entity_id"] = entity_id
    if event_class is not UNSET:
      field_dict["event_class"] = event_class
    if event_action is not UNSET:
      field_dict["event_action"] = event_action
    if agent_id is not UNSET:
      field_dict["agent_id"] = agent_id
    if resource_type is not UNSET:
      field_dict["resource_type"] = resource_type
    if resource_element_id is not UNSET:
      field_dict["resource_element_id"] = resource_element_id
    if effective_at is not UNSET:
      field_dict["effective_at"] = effective_at
    if due_date is not UNSET:
      field_dict["due_date"] = due_date
    if terms_days is not UNSET:
      field_dict["terms_days"] = terms_days
    if external_id is not UNSET:
      field_dict["external_id"] = external_id
    if external_url is not UNSET:
      field_dict["external_url"] = external_url
    if source_version is not UNSET:
      field_dict["source_version"] = source_version
    if amount is not UNSET:
      field_dict["amount"] = amount
    if currency is not UNSET:
      field_dict["currency"] = currency
    if description is not UNSET:
      field_dict["description"] = description
    if metadata is not UNSET:
      field_dict["metadata"] = metadata
    if dimension_ids is not UNSET:
      field_dict["dimension_ids"] = dimension_ids
    if obligated_by_event_id is not UNSET:
      field_dict["obligated_by_event_id"] = obligated_by_event_id
    if discharges_event_id is not UNSET:
      field_dict["discharges_event_id"] = discharges_event_id
    if document_id is not UNSET:
      field_dict["document_id"] = document_id
    if apply_handlers is not UNSET:
      field_dict["apply_handlers"] = apply_handlers

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.create_event_block_request_metadata import (
      CreateEventBlockRequestMetadata,
    )

    d = dict(src_dict)
    event_type = d.pop("event_type")

    event_category = CreateEventBlockRequestEventCategory(d.pop("event_category"))

    occurred_at = datetime.datetime.fromisoformat(d.pop("occurred_at"))

    source = d.pop("source")

    def _parse_entity_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    entity_id = _parse_entity_id(d.pop("entity_id", UNSET))

    _event_class = d.pop("event_class", UNSET)
    event_class: CreateEventBlockRequestEventClass | Unset
    if isinstance(_event_class, Unset):
      event_class = UNSET
    else:
      event_class = CreateEventBlockRequestEventClass(_event_class)

    def _parse_event_action(
      data: object,
    ) -> CreateEventBlockRequestEventActionType0 | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        event_action_type_0 = CreateEventBlockRequestEventActionType0(data)

        return event_action_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(CreateEventBlockRequestEventActionType0 | None | Unset, data)

    event_action = _parse_event_action(d.pop("event_action", UNSET))

    def _parse_agent_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    agent_id = _parse_agent_id(d.pop("agent_id", UNSET))

    def _parse_resource_type(
      data: object,
    ) -> CreateEventBlockRequestResourceTypeType0 | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        resource_type_type_0 = CreateEventBlockRequestResourceTypeType0(data)

        return resource_type_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(CreateEventBlockRequestResourceTypeType0 | None | Unset, data)

    resource_type = _parse_resource_type(d.pop("resource_type", UNSET))

    def _parse_resource_element_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    resource_element_id = _parse_resource_element_id(
      d.pop("resource_element_id", UNSET)
    )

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

    def _parse_terms_days(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    terms_days = _parse_terms_days(d.pop("terms_days", UNSET))

    def _parse_external_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    external_id = _parse_external_id(d.pop("external_id", UNSET))

    def _parse_external_url(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    external_url = _parse_external_url(d.pop("external_url", UNSET))

    def _parse_source_version(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    source_version = _parse_source_version(d.pop("source_version", UNSET))

    def _parse_amount(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    amount = _parse_amount(d.pop("amount", UNSET))

    currency = d.pop("currency", UNSET)

    def _parse_description(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    description = _parse_description(d.pop("description", UNSET))

    _metadata = d.pop("metadata", UNSET)
    metadata: CreateEventBlockRequestMetadata | Unset
    if isinstance(_metadata, Unset):
      metadata = UNSET
    else:
      metadata = CreateEventBlockRequestMetadata.from_dict(_metadata)

    dimension_ids = cast(list[str], d.pop("dimension_ids", UNSET))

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

    def _parse_document_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    document_id = _parse_document_id(d.pop("document_id", UNSET))

    apply_handlers = d.pop("apply_handlers", UNSET)

    create_event_block_request = cls(
      event_type=event_type,
      event_category=event_category,
      occurred_at=occurred_at,
      source=source,
      entity_id=entity_id,
      event_class=event_class,
      event_action=event_action,
      agent_id=agent_id,
      resource_type=resource_type,
      resource_element_id=resource_element_id,
      effective_at=effective_at,
      due_date=due_date,
      terms_days=terms_days,
      external_id=external_id,
      external_url=external_url,
      source_version=source_version,
      amount=amount,
      currency=currency,
      description=description,
      metadata=metadata,
      dimension_ids=dimension_ids,
      obligated_by_event_id=obligated_by_event_id,
      discharges_event_id=discharges_event_id,
      document_id=document_id,
      apply_handlers=apply_handlers,
    )

    create_event_block_request.additional_properties = d
    return create_event_block_request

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
