from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
  from ..models.fiscal_period_summary import FiscalPeriodSummary
  from ..models.pending_obligation_detail_response import (
    PendingObligationDetailResponse,
  )


T = TypeVar("T", bound="FiscalCalendarResponse")


@_attrs_define
class FiscalCalendarResponse:
  """Current fiscal calendar state for one entity of a graph.

  Attributes:
      graph_id (str):
      fiscal_year_start_month (int):
      entity_id (None | str | Unset): The entity whose calendar this is.
      closed_through (None | str | Unset): Latest closed period (YYYY-MM), or null if nothing closed
      close_target (None | str | Unset): Target period the user wants closed through (YYYY-MM)
      gap_periods (int | Unset): Number of periods between closed_through and close_target (inclusive of
          close_target). 0 means caught up. Default: 0.
      catch_up_sequence (list[str] | Unset): Ordered list of periods that a close run would process
      closeable_now (bool | Unset): Whether the next period in the catch-up sequence passes all closeable gates
          Default: False.
      blockers (list[str] | Unset): Structured blocker codes when closeable_now is False: 'sequence_violation',
          'period_incomplete', 'sync_stale', 'calendar_not_initialized', 'period_already_closed', 'pending_obligations',
          'stranded_obligations', 'reconciling_items', 'unposted_source_events', 'unreconciled_accounts',
          'schedule_mismatches', 'unmapped_accounts', 'held_bank_lines', 'settlements_off_account'; on the consolidation
          entity, whose close is the group's, also 'entity_open', 'adjustments_unposted', 'residual_unexplained',
          'consolidated_does_not_foot'
      pending_obligation_count (int | Unset): Number of pending schedule_entry_due events blocking close. Non-zero
          only when `pending_obligations` is in `blockers`. Default: 0.
      pending_obligation_sample (list[PendingObligationDetailResponse] | Unset): Sample of up to 5 pending obligations
          (schedule_id, schedule_name, period, event_id) ordered by occurred_at. Use `list-event-blocks` with
          event_type=schedule_entry_due&status=pending for the full set.
      earliest_pending_period (None | str | Unset): Earliest period (YYYY-MM) with a pending obligation blocking
          close. Null when no pending_obligations blocker is active.
      sync_stale_days (int | None | Unset): Days the most recent sync is stale relative to the period to close.
          Populated only when `sync_stale` is in `blockers` and last_sync_at exists (null when there's a connection but no
          sync has ever run).
      stranded_obligation_count (int | Unset): Matured schedule_entry_due events already at 'classified' with no
          drafted closing entry for their (schedule, period) — adjusting entries a close would silently omit. Resolve by
          running promote-obligations with dispatch_handlers=true (which reaches them) or voiding the obligation. Default:
          0.
      stranded_obligation_sample (list[PendingObligationDetailResponse] | Unset): Sample of up to 5 stranded
          obligations (schedule_id, schedule_name, period, event_id) ordered by occurred_at.
      reconciling_item_count (int | Unset): Posted events in or before this period whose source payload changed
          afterwards and that nobody has dispositioned — differences between the books and the source system. Resolve each
          with resolve-reconciling-item, or close over them knowingly with allow_reconciling_items. Default: 0.
      reconciling_item_sample (list[str] | Unset): Source identifiers (or event ids) of up to 5 unresolved reconciling
          items, so the blocker names what is holding the close.
      unposted_source_event_count (int | Unset): Source events dated in this period that were never committed: bank-
          feed lines still captured or classified, and QuickBooks transactions whose automatic posting failed. Commit or
          void each, or close over them knowingly with allow_unposted_source_events. Default: 0.
      unposted_source_event_sample (list[str] | Unset): Source identifiers (or event ids) of up to 5 unposted source
          events, so the blocker names what is holding the close.
      held_bank_line_count (int | Unset): Bank lines a sync held out of an earlier, closed month — dated there,
          arriving after it closed — that no close has decided on. They block the next close: reopen the month they are
          dated in, which gives them back to post, or close over them knowingly with allow_held_bank_lines. Listed by
          list-event-blocks with status='voided' and void_reason 'feed_in_closed_month'. Default: 0.
      held_bank_line_sample (list[str] | Unset): Up to 5 held lines, oldest first, as 'date: description amount [event
          id]', so the blocker names what is holding the close.
      unreconciled_account_count (int | Unset): Reconciliations the close waits on that are not reconciled for this
          period, including any never compared for it. Run refresh-reconciliations and clear what it reports, release one
          with set-reconciliation-policy, or close over them knowingly with allow_unreconciled_accounts. Default: 0.
      unreconciled_account_sample (list[str] | Unset): Name and status of up to 5 of those reconciliations, so the
          blocker names what is holding the close.
      schedule_mismatch_count (int | Unset): Accounts a schedule carries a balance on (a prepaid, accumulated
          depreciation, an asset's cost, a loan) whose ledger balance at the period end, as the close will leave it,
          differs to the cent from what the schedules say. Correct the books or the schedule (preview-reconciliations with
          method 'schedule_register' shows each side), give the account a schedule reconciliation the close waits on, or
          close over them knowingly with allow_schedule_mismatches. An account with a schedule reconciliation the close
          already waits on, or one released with set-reconciliation-policy, is left to that reconciliation. Default: 0.
      schedule_mismatch_sample (list[str] | Unset): Up to 5 of those accounts, largest difference first, as 'account:
          ledger X, schedules Y, difference Z (schedule names)', so the blocker names what is holding the close.
      unmapped_account_count (int | Unset): Accounts in this entity's chart with postings through the period that its
          mapping does not map to a reporting concept. Their balances are in no statement, so the month cannot be stated
          until each is mapped: suggest-mapping, then create-mapping-association. No override lifts it. Default: 0.
      unmapped_account_sample (list[str] | Unset): Code and name of up to 5 of those accounts, so the blocker names
          what is holding the close.
      settlement_off_account_count (int | Unset): Payments that settle a bill or an invoice without posting to the
          account it stands on, so the document reads as paid while its balance stays and the amount is booked twice.
          Correct the payment's account, or clear the settlement with update-event-block (an empty discharges_event_id).
          No override lifts it. Default: 0.
      settlement_off_account_sample (list[str] | Unset): Up to 5 of those payments, oldest first: the date, event id,
          what it settles and what it posts to the document's accounts.
      group_open_entities (list[str] | Unset): The group close: the entities the month consolidates, the parent and
          its equity-method members included, that have not closed it. Close each first.
      group_pending_adjustments (list[str] | Unset): The group close: the consolidating entries the consolidation
          entity neither holds nor has drafted, by kind and member, or what the engine left out and why. Run propose-
          consolidation-entries.
      group_unexplained (list[str] | Unset): The group close: residuals and intercompany disagreements left
          unexplained. Correct the books or post the explaining entry, or close over them knowingly with
          allow_unexplained_residuals.
      group_not_footing (list[str] | Unset): The group close: the consolidated balance sheet's and equity statement's
          validation failures for the month.
      last_close_at (datetime.datetime | None | Unset):
      initialized_at (datetime.datetime | None | Unset):
      last_sync_at (datetime.datetime | None | Unset): Most recent QB sync timestamp (if connected)
      periods (list[FiscalPeriodSummary] | Unset): Fiscal period rows for this graph
  """

  graph_id: str
  fiscal_year_start_month: int
  entity_id: None | str | Unset = UNSET
  closed_through: None | str | Unset = UNSET
  close_target: None | str | Unset = UNSET
  gap_periods: int | Unset = 0
  catch_up_sequence: list[str] | Unset = UNSET
  closeable_now: bool | Unset = False
  blockers: list[str] | Unset = UNSET
  pending_obligation_count: int | Unset = 0
  pending_obligation_sample: list[PendingObligationDetailResponse] | Unset = UNSET
  earliest_pending_period: None | str | Unset = UNSET
  sync_stale_days: int | None | Unset = UNSET
  stranded_obligation_count: int | Unset = 0
  stranded_obligation_sample: list[PendingObligationDetailResponse] | Unset = UNSET
  reconciling_item_count: int | Unset = 0
  reconciling_item_sample: list[str] | Unset = UNSET
  unposted_source_event_count: int | Unset = 0
  unposted_source_event_sample: list[str] | Unset = UNSET
  held_bank_line_count: int | Unset = 0
  held_bank_line_sample: list[str] | Unset = UNSET
  unreconciled_account_count: int | Unset = 0
  unreconciled_account_sample: list[str] | Unset = UNSET
  schedule_mismatch_count: int | Unset = 0
  schedule_mismatch_sample: list[str] | Unset = UNSET
  unmapped_account_count: int | Unset = 0
  unmapped_account_sample: list[str] | Unset = UNSET
  settlement_off_account_count: int | Unset = 0
  settlement_off_account_sample: list[str] | Unset = UNSET
  group_open_entities: list[str] | Unset = UNSET
  group_pending_adjustments: list[str] | Unset = UNSET
  group_unexplained: list[str] | Unset = UNSET
  group_not_footing: list[str] | Unset = UNSET
  last_close_at: datetime.datetime | None | Unset = UNSET
  initialized_at: datetime.datetime | None | Unset = UNSET
  last_sync_at: datetime.datetime | None | Unset = UNSET
  periods: list[FiscalPeriodSummary] | Unset = UNSET
  additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

  def to_dict(self) -> dict[str, Any]:
    graph_id = self.graph_id

    fiscal_year_start_month = self.fiscal_year_start_month

    entity_id: None | str | Unset
    if isinstance(self.entity_id, Unset):
      entity_id = UNSET
    else:
      entity_id = self.entity_id

    closed_through: None | str | Unset
    if isinstance(self.closed_through, Unset):
      closed_through = UNSET
    else:
      closed_through = self.closed_through

    close_target: None | str | Unset
    if isinstance(self.close_target, Unset):
      close_target = UNSET
    else:
      close_target = self.close_target

    gap_periods = self.gap_periods

    catch_up_sequence: list[str] | Unset = UNSET
    if not isinstance(self.catch_up_sequence, Unset):
      catch_up_sequence = self.catch_up_sequence

    closeable_now = self.closeable_now

    blockers: list[str] | Unset = UNSET
    if not isinstance(self.blockers, Unset):
      blockers = self.blockers

    pending_obligation_count = self.pending_obligation_count

    pending_obligation_sample: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.pending_obligation_sample, Unset):
      pending_obligation_sample = []
      for pending_obligation_sample_item_data in self.pending_obligation_sample:
        pending_obligation_sample_item = pending_obligation_sample_item_data.to_dict()
        pending_obligation_sample.append(pending_obligation_sample_item)

    earliest_pending_period: None | str | Unset
    if isinstance(self.earliest_pending_period, Unset):
      earliest_pending_period = UNSET
    else:
      earliest_pending_period = self.earliest_pending_period

    sync_stale_days: int | None | Unset
    if isinstance(self.sync_stale_days, Unset):
      sync_stale_days = UNSET
    else:
      sync_stale_days = self.sync_stale_days

    stranded_obligation_count = self.stranded_obligation_count

    stranded_obligation_sample: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.stranded_obligation_sample, Unset):
      stranded_obligation_sample = []
      for stranded_obligation_sample_item_data in self.stranded_obligation_sample:
        stranded_obligation_sample_item = stranded_obligation_sample_item_data.to_dict()
        stranded_obligation_sample.append(stranded_obligation_sample_item)

    reconciling_item_count = self.reconciling_item_count

    reconciling_item_sample: list[str] | Unset = UNSET
    if not isinstance(self.reconciling_item_sample, Unset):
      reconciling_item_sample = self.reconciling_item_sample

    unposted_source_event_count = self.unposted_source_event_count

    unposted_source_event_sample: list[str] | Unset = UNSET
    if not isinstance(self.unposted_source_event_sample, Unset):
      unposted_source_event_sample = self.unposted_source_event_sample

    held_bank_line_count = self.held_bank_line_count

    held_bank_line_sample: list[str] | Unset = UNSET
    if not isinstance(self.held_bank_line_sample, Unset):
      held_bank_line_sample = self.held_bank_line_sample

    unreconciled_account_count = self.unreconciled_account_count

    unreconciled_account_sample: list[str] | Unset = UNSET
    if not isinstance(self.unreconciled_account_sample, Unset):
      unreconciled_account_sample = self.unreconciled_account_sample

    schedule_mismatch_count = self.schedule_mismatch_count

    schedule_mismatch_sample: list[str] | Unset = UNSET
    if not isinstance(self.schedule_mismatch_sample, Unset):
      schedule_mismatch_sample = self.schedule_mismatch_sample

    unmapped_account_count = self.unmapped_account_count

    unmapped_account_sample: list[str] | Unset = UNSET
    if not isinstance(self.unmapped_account_sample, Unset):
      unmapped_account_sample = self.unmapped_account_sample

    settlement_off_account_count = self.settlement_off_account_count

    settlement_off_account_sample: list[str] | Unset = UNSET
    if not isinstance(self.settlement_off_account_sample, Unset):
      settlement_off_account_sample = self.settlement_off_account_sample

    group_open_entities: list[str] | Unset = UNSET
    if not isinstance(self.group_open_entities, Unset):
      group_open_entities = self.group_open_entities

    group_pending_adjustments: list[str] | Unset = UNSET
    if not isinstance(self.group_pending_adjustments, Unset):
      group_pending_adjustments = self.group_pending_adjustments

    group_unexplained: list[str] | Unset = UNSET
    if not isinstance(self.group_unexplained, Unset):
      group_unexplained = self.group_unexplained

    group_not_footing: list[str] | Unset = UNSET
    if not isinstance(self.group_not_footing, Unset):
      group_not_footing = self.group_not_footing

    last_close_at: None | str | Unset
    if isinstance(self.last_close_at, Unset):
      last_close_at = UNSET
    elif isinstance(self.last_close_at, datetime.datetime):
      last_close_at = self.last_close_at.isoformat()
    else:
      last_close_at = self.last_close_at

    initialized_at: None | str | Unset
    if isinstance(self.initialized_at, Unset):
      initialized_at = UNSET
    elif isinstance(self.initialized_at, datetime.datetime):
      initialized_at = self.initialized_at.isoformat()
    else:
      initialized_at = self.initialized_at

    last_sync_at: None | str | Unset
    if isinstance(self.last_sync_at, Unset):
      last_sync_at = UNSET
    elif isinstance(self.last_sync_at, datetime.datetime):
      last_sync_at = self.last_sync_at.isoformat()
    else:
      last_sync_at = self.last_sync_at

    periods: list[dict[str, Any]] | Unset = UNSET
    if not isinstance(self.periods, Unset):
      periods = []
      for periods_item_data in self.periods:
        periods_item = periods_item_data.to_dict()
        periods.append(periods_item)

    field_dict: dict[str, Any] = {}
    field_dict.update(self.additional_properties)
    field_dict.update(
      {
        "graph_id": graph_id,
        "fiscal_year_start_month": fiscal_year_start_month,
      }
    )
    if entity_id is not UNSET:
      field_dict["entity_id"] = entity_id
    if closed_through is not UNSET:
      field_dict["closed_through"] = closed_through
    if close_target is not UNSET:
      field_dict["close_target"] = close_target
    if gap_periods is not UNSET:
      field_dict["gap_periods"] = gap_periods
    if catch_up_sequence is not UNSET:
      field_dict["catch_up_sequence"] = catch_up_sequence
    if closeable_now is not UNSET:
      field_dict["closeable_now"] = closeable_now
    if blockers is not UNSET:
      field_dict["blockers"] = blockers
    if pending_obligation_count is not UNSET:
      field_dict["pending_obligation_count"] = pending_obligation_count
    if pending_obligation_sample is not UNSET:
      field_dict["pending_obligation_sample"] = pending_obligation_sample
    if earliest_pending_period is not UNSET:
      field_dict["earliest_pending_period"] = earliest_pending_period
    if sync_stale_days is not UNSET:
      field_dict["sync_stale_days"] = sync_stale_days
    if stranded_obligation_count is not UNSET:
      field_dict["stranded_obligation_count"] = stranded_obligation_count
    if stranded_obligation_sample is not UNSET:
      field_dict["stranded_obligation_sample"] = stranded_obligation_sample
    if reconciling_item_count is not UNSET:
      field_dict["reconciling_item_count"] = reconciling_item_count
    if reconciling_item_sample is not UNSET:
      field_dict["reconciling_item_sample"] = reconciling_item_sample
    if unposted_source_event_count is not UNSET:
      field_dict["unposted_source_event_count"] = unposted_source_event_count
    if unposted_source_event_sample is not UNSET:
      field_dict["unposted_source_event_sample"] = unposted_source_event_sample
    if held_bank_line_count is not UNSET:
      field_dict["held_bank_line_count"] = held_bank_line_count
    if held_bank_line_sample is not UNSET:
      field_dict["held_bank_line_sample"] = held_bank_line_sample
    if unreconciled_account_count is not UNSET:
      field_dict["unreconciled_account_count"] = unreconciled_account_count
    if unreconciled_account_sample is not UNSET:
      field_dict["unreconciled_account_sample"] = unreconciled_account_sample
    if schedule_mismatch_count is not UNSET:
      field_dict["schedule_mismatch_count"] = schedule_mismatch_count
    if schedule_mismatch_sample is not UNSET:
      field_dict["schedule_mismatch_sample"] = schedule_mismatch_sample
    if unmapped_account_count is not UNSET:
      field_dict["unmapped_account_count"] = unmapped_account_count
    if unmapped_account_sample is not UNSET:
      field_dict["unmapped_account_sample"] = unmapped_account_sample
    if settlement_off_account_count is not UNSET:
      field_dict["settlement_off_account_count"] = settlement_off_account_count
    if settlement_off_account_sample is not UNSET:
      field_dict["settlement_off_account_sample"] = settlement_off_account_sample
    if group_open_entities is not UNSET:
      field_dict["group_open_entities"] = group_open_entities
    if group_pending_adjustments is not UNSET:
      field_dict["group_pending_adjustments"] = group_pending_adjustments
    if group_unexplained is not UNSET:
      field_dict["group_unexplained"] = group_unexplained
    if group_not_footing is not UNSET:
      field_dict["group_not_footing"] = group_not_footing
    if last_close_at is not UNSET:
      field_dict["last_close_at"] = last_close_at
    if initialized_at is not UNSET:
      field_dict["initialized_at"] = initialized_at
    if last_sync_at is not UNSET:
      field_dict["last_sync_at"] = last_sync_at
    if periods is not UNSET:
      field_dict["periods"] = periods

    return field_dict

  @classmethod
  def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
    from ..models.fiscal_period_summary import FiscalPeriodSummary
    from ..models.pending_obligation_detail_response import (
      PendingObligationDetailResponse,
    )

    d = dict(src_dict)
    graph_id = d.pop("graph_id")

    fiscal_year_start_month = d.pop("fiscal_year_start_month")

    def _parse_entity_id(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    entity_id = _parse_entity_id(d.pop("entity_id", UNSET))

    def _parse_closed_through(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    closed_through = _parse_closed_through(d.pop("closed_through", UNSET))

    def _parse_close_target(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    close_target = _parse_close_target(d.pop("close_target", UNSET))

    gap_periods = d.pop("gap_periods", UNSET)

    catch_up_sequence = cast(list[str], d.pop("catch_up_sequence", UNSET))

    closeable_now = d.pop("closeable_now", UNSET)

    blockers = cast(list[str], d.pop("blockers", UNSET))

    pending_obligation_count = d.pop("pending_obligation_count", UNSET)

    _pending_obligation_sample = d.pop("pending_obligation_sample", UNSET)
    pending_obligation_sample: list[PendingObligationDetailResponse] | Unset = UNSET
    if _pending_obligation_sample is not UNSET:
      pending_obligation_sample = []
      for pending_obligation_sample_item_data in _pending_obligation_sample:
        pending_obligation_sample_item = PendingObligationDetailResponse.from_dict(
          pending_obligation_sample_item_data
        )

        pending_obligation_sample.append(pending_obligation_sample_item)

    def _parse_earliest_pending_period(data: object) -> None | str | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(None | str | Unset, data)

    earliest_pending_period = _parse_earliest_pending_period(
      d.pop("earliest_pending_period", UNSET)
    )

    def _parse_sync_stale_days(data: object) -> int | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      return cast(int | None | Unset, data)

    sync_stale_days = _parse_sync_stale_days(d.pop("sync_stale_days", UNSET))

    stranded_obligation_count = d.pop("stranded_obligation_count", UNSET)

    _stranded_obligation_sample = d.pop("stranded_obligation_sample", UNSET)
    stranded_obligation_sample: list[PendingObligationDetailResponse] | Unset = UNSET
    if _stranded_obligation_sample is not UNSET:
      stranded_obligation_sample = []
      for stranded_obligation_sample_item_data in _stranded_obligation_sample:
        stranded_obligation_sample_item = PendingObligationDetailResponse.from_dict(
          stranded_obligation_sample_item_data
        )

        stranded_obligation_sample.append(stranded_obligation_sample_item)

    reconciling_item_count = d.pop("reconciling_item_count", UNSET)

    reconciling_item_sample = cast(list[str], d.pop("reconciling_item_sample", UNSET))

    unposted_source_event_count = d.pop("unposted_source_event_count", UNSET)

    unposted_source_event_sample = cast(
      list[str], d.pop("unposted_source_event_sample", UNSET)
    )

    held_bank_line_count = d.pop("held_bank_line_count", UNSET)

    held_bank_line_sample = cast(list[str], d.pop("held_bank_line_sample", UNSET))

    unreconciled_account_count = d.pop("unreconciled_account_count", UNSET)

    unreconciled_account_sample = cast(
      list[str], d.pop("unreconciled_account_sample", UNSET)
    )

    schedule_mismatch_count = d.pop("schedule_mismatch_count", UNSET)

    schedule_mismatch_sample = cast(list[str], d.pop("schedule_mismatch_sample", UNSET))

    unmapped_account_count = d.pop("unmapped_account_count", UNSET)

    unmapped_account_sample = cast(list[str], d.pop("unmapped_account_sample", UNSET))

    settlement_off_account_count = d.pop("settlement_off_account_count", UNSET)

    settlement_off_account_sample = cast(
      list[str], d.pop("settlement_off_account_sample", UNSET)
    )

    group_open_entities = cast(list[str], d.pop("group_open_entities", UNSET))

    group_pending_adjustments = cast(
      list[str], d.pop("group_pending_adjustments", UNSET)
    )

    group_unexplained = cast(list[str], d.pop("group_unexplained", UNSET))

    group_not_footing = cast(list[str], d.pop("group_not_footing", UNSET))

    def _parse_last_close_at(data: object) -> datetime.datetime | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        last_close_at_type_0 = datetime.datetime.fromisoformat(data)

        return last_close_at_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(datetime.datetime | None | Unset, data)

    last_close_at = _parse_last_close_at(d.pop("last_close_at", UNSET))

    def _parse_initialized_at(data: object) -> datetime.datetime | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        initialized_at_type_0 = datetime.datetime.fromisoformat(data)

        return initialized_at_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(datetime.datetime | None | Unset, data)

    initialized_at = _parse_initialized_at(d.pop("initialized_at", UNSET))

    def _parse_last_sync_at(data: object) -> datetime.datetime | None | Unset:
      if data is None:
        return data
      if isinstance(data, Unset):
        return data
      try:
        if not isinstance(data, str):
          raise TypeError()
        last_sync_at_type_0 = datetime.datetime.fromisoformat(data)

        return last_sync_at_type_0
      except (TypeError, ValueError, AttributeError, KeyError):
        pass
      return cast(datetime.datetime | None | Unset, data)

    last_sync_at = _parse_last_sync_at(d.pop("last_sync_at", UNSET))

    _periods = d.pop("periods", UNSET)
    periods: list[FiscalPeriodSummary] | Unset = UNSET
    if _periods is not UNSET:
      periods = []
      for periods_item_data in _periods:
        periods_item = FiscalPeriodSummary.from_dict(periods_item_data)

        periods.append(periods_item)

    fiscal_calendar_response = cls(
      graph_id=graph_id,
      fiscal_year_start_month=fiscal_year_start_month,
      entity_id=entity_id,
      closed_through=closed_through,
      close_target=close_target,
      gap_periods=gap_periods,
      catch_up_sequence=catch_up_sequence,
      closeable_now=closeable_now,
      blockers=blockers,
      pending_obligation_count=pending_obligation_count,
      pending_obligation_sample=pending_obligation_sample,
      earliest_pending_period=earliest_pending_period,
      sync_stale_days=sync_stale_days,
      stranded_obligation_count=stranded_obligation_count,
      stranded_obligation_sample=stranded_obligation_sample,
      reconciling_item_count=reconciling_item_count,
      reconciling_item_sample=reconciling_item_sample,
      unposted_source_event_count=unposted_source_event_count,
      unposted_source_event_sample=unposted_source_event_sample,
      held_bank_line_count=held_bank_line_count,
      held_bank_line_sample=held_bank_line_sample,
      unreconciled_account_count=unreconciled_account_count,
      unreconciled_account_sample=unreconciled_account_sample,
      schedule_mismatch_count=schedule_mismatch_count,
      schedule_mismatch_sample=schedule_mismatch_sample,
      unmapped_account_count=unmapped_account_count,
      unmapped_account_sample=unmapped_account_sample,
      settlement_off_account_count=settlement_off_account_count,
      settlement_off_account_sample=settlement_off_account_sample,
      group_open_entities=group_open_entities,
      group_pending_adjustments=group_pending_adjustments,
      group_unexplained=group_unexplained,
      group_not_footing=group_not_footing,
      last_close_at=last_close_at,
      initialized_at=initialized_at,
      last_sync_at=last_sync_at,
      periods=periods,
    )

    fiscal_calendar_response.additional_properties = d
    return fiscal_calendar_response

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
