"""Unit tests for LedgerClient.

LedgerClient speaks two wire protocols:

1. Reads → GraphQL at POST /extensions/{graph_id}/graphql
2. Writes → POST /extensions/roboledger/{graph_id}/operations/{name}

These tests mock at the function-import boundary: GraphQL reads patch
`GraphQLClient.execute`, and REST writes patch the `op_*` callables that
`ledger_client` imported at module level.
"""

from __future__ import annotations

from http import HTTPStatus
from unittest.mock import Mock, patch

import pytest

from robosystems_client.clients.ledger_client import LedgerClient
from robosystems_client.models.operation_envelope import OperationEnvelope
from robosystems_client.models.operation_envelope_status import OperationEnvelopeStatus
from robosystems_client.types import UNSET


# ── Helpers ────────────────────────────────────────────────────────────


def _envelope(
  operation: str,
  result: dict | list | None,
  status: OperationEnvelopeStatus = OperationEnvelopeStatus.COMPLETED,
) -> OperationEnvelope:
  return OperationEnvelope(
    operation=operation,
    operation_id=f"op_{operation.upper()}_01",
    status=status,
    result=result,
    at="2026-04-14T12:00:00Z",
  )


def _mock_response(
  envelope: OperationEnvelope, status_code: int = HTTPStatus.OK
) -> Mock:
  resp = Mock()
  resp.status_code = status_code
  resp.parsed = envelope
  resp.content = b""
  return resp


# ── Init ───────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestLedgerClientInit:
  def test_client_initialization(self, mock_config):
    client = LedgerClient(mock_config)
    assert client.base_url == "http://localhost:8000"
    assert client.token == "test-api-key"
    assert client.headers == {"X-API-Key": "test-api-key"}
    assert client.timeout == 60

  def test_get_client_no_token(self, mock_config):
    mock_config["token"] = None
    client = LedgerClient(mock_config)
    with pytest.raises(RuntimeError, match="No API key"):
      client._get_client()

  def test_get_graphql_client_no_token(self, mock_config):
    mock_config["token"] = None
    client = LedgerClient(mock_config)
    with pytest.raises(RuntimeError, match="No API key"):
      client._get_graphql_client()


# ── Reads (GraphQL) ────────────────────────────────────────────────────


@pytest.mark.unit
class TestLedgerReads:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_entity_returns_typed_model(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "entity": {
        "id": "ent_1",
        "name": "ACME Corp",
        "legalName": "ACME Corporation Inc.",
        "uri": None,
        "cik": None,
        "ticker": None,
        "exchange": None,
        "sic": None,
        "sicDescription": None,
        "category": None,
        "stateOfIncorporation": None,
        "fiscalYearEnd": None,
        "taxId": None,
        "lei": None,
        "industry": None,
        "entityType": "corporation",
        "reportingStyleId": None,
        "phone": None,
        "website": None,
        "status": "active",
        "isParent": False,
        "parentEntityId": None,
        "ownershipPct": None,
        "consolidationMethod": "none",
        "entityRole": "operating",
        "joinedOn": None,
        "leftOn": "2026-09-30",
        "isFormer": True,
        "source": "qb",
        "sourceId": None,
        "sourceGraphId": None,
        "connectionId": None,
        "addressLine1": None,
        "addressCity": None,
        "addressState": None,
        "addressPostalCode": None,
        "addressCountry": None,
        "createdAt": None,
        "updatedAt": None,
      }
    }
    client = LedgerClient(mock_config)
    entity = client.get_entity(graph_id)
    assert entity is not None
    assert entity.id == "ent_1"
    assert entity.legal_name == "ACME Corporation Inc."
    assert entity.entity_type == "corporation"
    assert entity.left_on is not None
    assert entity.is_former is True
    # graph_id passed through as first positional arg
    assert mock_execute.call_args[0][0] == graph_id

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_entity_returns_none_when_missing(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"entity": None}
    client = LedgerClient(mock_config)
    assert client.get_entity(graph_id) is None

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_entities(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "entities": [
        {
          "id": "ent_1",
          "name": "ACME",
          "legalName": None,
          "ticker": None,
          "cik": None,
          "industry": None,
          "entityType": None,
          "status": "active",
          "isParent": True,
          "parentEntityId": None,
          "ownershipPct": None,
          "consolidationMethod": "full",
          "entityRole": "operating",
          "joinedOn": None,
          "leftOn": None,
          "isFormer": False,
          "source": "qb",
          "sourceGraphId": None,
          "connectionId": None,
          "createdAt": None,
          "updatedAt": None,
        }
      ]
    }
    client = LedgerClient(mock_config)
    entities = client.list_entities(graph_id)
    assert len(entities) == 1
    assert entities[0].id == "ent_1"
    assert entities[0].is_parent is True
    assert entities[0].is_former is False

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_accounts_with_pagination(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "accounts": {
        "accounts": [
          {
            "id": "acc_1",
            "code": "1000",
            "name": "Cash",
            "description": None,
            "trait": "asset",
            "subClassification": None,
            "balanceType": "debit",
            "parentId": None,
            "depth": 0,
            "currency": "USD",
            "isActive": True,
            "isPlaceholder": False,
            "accountType": None,
            "externalId": None,
            "externalSource": None,
          }
        ],
        "pagination": {"total": 1, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    result = client.list_accounts(graph_id, classification="asset", limit=50)
    assert result is not None
    assert len(result.accounts) == 1
    assert result.accounts[0].sub_classification is None
    assert result.pagination.has_more is False
    # Variables forwarded (positional call from ledger_client._query)
    variables = mock_execute.call_args[0][2]
    assert variables["classification"] == "asset"
    assert variables["limit"] == 50

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_reports_default_leaves_lifecycle_to_the_server(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"reports": {"reports": []}}
    client = LedgerClient(mock_config)
    assert client.list_reports(graph_id) == []
    query, variables = mock_execute.call_args[0][1], mock_execute.call_args[0][2]
    assert "reports(lifecycle: $lifecycle, entityId: $entityId)" in query
    assert "filingStatus" in query
    assert not variables

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_reports_leaves_sections_out_unless_asked(
    self, mock_execute, mock_config, graph_id
  ):
    row = {
      "id": "rpt_1",
      "entityId": None,
      "name": "FY2025",
      "taxonomyId": "tax_1",
      "generationStatus": "published",
      "filingStatus": "draft",
      "periodType": "annual",
      "periodStart": None,
      "periodEnd": None,
      "comparative": False,
      "mappingId": None,
      "aiGenerated": False,
      "createdAt": "2026-01-01T00:00:00Z",
      "lastGenerated": None,
      "entityName": "Acme",
      "sourceGraphId": None,
      "sourceReportId": None,
      "sharedAt": None,
      "origin": "uploaded",
      "periods": None,
    }
    section = {"id": "str_1", "name": "Balance Sheet", "blockType": "balance_sheet"}
    client = LedgerClient(mock_config)

    mock_execute.return_value = {"reports": {"reports": [dict(row)]}}
    reports = client.list_reports(graph_id)
    query, variables = mock_execute.call_args[0][1], mock_execute.call_args[0][2]
    # The document switches the field on a variable whose default is false.
    assert "$structures: Boolean = false" in query
    assert "structures @include(if: $structures)" in query
    assert not variables
    assert reports[0].structures == []

    mock_execute.return_value = {
      "reports": {"reports": [{**row, "structures": [section]}]}
    }
    reports = client.list_reports(graph_id, structures=True)
    assert mock_execute.call_args[0][2] == {"structures": True}
    assert [s.id for s in reports[0].structures] == ["str_1"]

  @pytest.mark.parametrize(
    ("lifecycle", "sent"),
    [("archived", "ARCHIVED"), ("ALL", "ALL"), ("current", "CURRENT")],
  )
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_reports_forwards_lifecycle(
    self, mock_execute, lifecycle, sent, mock_config, graph_id
  ):
    mock_execute.return_value = {"reports": {"reports": []}}
    client = LedgerClient(mock_config)
    client.list_reports(graph_id, lifecycle=lifecycle)
    assert mock_execute.call_args[0][2] == {"lifecycle": sent}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_trial_balance(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "trialBalance": {
        "totalDebits": 1000,
        "totalCredits": 1000,
        "sliced": False,
        "rows": [],
      }
    }
    client = LedgerClient(mock_config)
    tb = client.get_trial_balance(
      graph_id, start_date="2026-01-01", end_date="2026-03-31"
    )
    assert tb is not None
    assert tb.total_debits == 1000
    variables = mock_execute.call_args[0][2]
    assert variables["startDate"] == "2026-01-01"
    assert variables["endDate"] == "2026-03-31"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_account_register(self, mock_execute, mock_config, graph_id):
    line = {
      "lineId": "li_1",
      "entryId": "je_1",
      "entryNumber": None,
      "postingDate": "2026-09-03",
      "entryType": "standard",
      "provenance": None,
      "status": "posted",
      "memo": None,
      "description": None,
      "debit": 25.0,
      "credit": 0.0,
      "balance": 125.0,
      "triggeredByEventId": "evt_1",
      "triggeredByEventType": "sale",
      "reversalOf": None,
      "reversedBy": None,
      "agentId": "agt_acme",
      "agentName": "Acme",
      "flowElementId": None,
      "dimensions": [],
    }
    mock_execute.return_value = {
      "accountRegister": {
        "account": {
          "id": "elem_cash",
          "code": "1000",
          "name": "Cash",
          "balanceType": "debit",
          "trait": "asset",
          "temporary": False,
        },
        "entityId": "ent_sub",
        "startDate": "2026-09-01",
        "endDate": "2026-09-30",
        "openingFrom": None,
        "openingBalance": 100.0,
        "totalDebits": 25.0,
        "totalCredits": 0.0,
        "closingBalance": 125.0,
        "lineCount": 1,
        "pageOpeningBalance": 100.0,
        "nextCursor": None,
        "sliced": True,
        "draftsTruncated": False,
        "lines": [line],
        "drafts": [],
      }
    }
    client = LedgerClient(mock_config)
    register = client.get_account_register(
      graph_id,
      "elem_cash",
      start_date="2026-09-01",
      end_date="2026-09-30",
      entity_id="ent_sub",
      dimension_type="department",
      dimension_member_id="unallocated",
      after="cur_1",
      limit=50,
    )
    assert register is not None
    assert register.closing_balance == 125.0
    assert register.lines[0].triggered_by_event_type == "sale"
    variables = mock_execute.call_args[0][2]
    assert variables == {
      "accountId": "elem_cash",
      "startDate": "2026-09-01",
      "endDate": "2026-09-30",
      "entityId": "ent_sub",
      "dimensionType": "department",
      "dimensionMemberId": "unallocated",
      "includeDrafts": False,
      "after": "cur_1",
      "limit": 50,
    }

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_mappings_unwraps_structures(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "mappings": {
        "structures": [
          {
            "id": "map_1",
            "name": "CoA → GAAP",
            "description": None,
            "blockType": "coa_mapping",
            "taxonomyId": "tax_map_gaap",
            "isActive": True,
            "framework": "rs-gaap",
            "entityId": "ent_sub",
          }
        ]
      }
    }
    client = LedgerClient(mock_config)
    mappings = client.list_mappings(graph_id, entity_id="ent_sub")
    assert len(mappings) == 1
    assert mappings[0].block_type == "coa_mapping"
    assert mappings[0].framework == "rs-gaap"
    assert mappings[0].entity_id == "ent_sub"
    assert mock_execute.call_args[0][2] == {"entityId": "ent_sub"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_fiscal_calendar(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "fiscalCalendar": {
        "graphId": graph_id,
        "entityId": None,
        "fiscalYearStartMonth": 1,
        "closedThrough": "2026-02",
        "closeTarget": "2026-03",
        "gapPeriods": 0,
        "catchUpSequence": [],
        "closeableNow": True,
        "blockers": [],
        "pendingObligationCount": 0,
        "pendingObligationSample": [],
        "earliestPendingPeriod": None,
        "strandedObligationCount": 0,
        "strandedObligationSample": [],
        "reconcilingItemCount": 0,
        "reconcilingItemSample": [],
        "unpostedSourceEventCount": 0,
        "unpostedSourceEventSample": [],
        "unreconciledAccountCount": 0,
        "unreconciledAccountSample": [],
        "scheduleMismatchCount": 0,
        "scheduleMismatchSample": [],
        "heldBankLineCount": 0,
        "heldBankLineSample": [],
        "settlementOffAccountCount": 0,
        "settlementOffAccountSample": [],
        "unmappedAccountCount": 0,
        "unmappedAccountSample": [],
        "groupOpenEntities": [],
        "groupPendingAdjustments": [],
        "groupUnexplained": [],
        "groupNotFooting": [],
        "syncStaleDays": None,
        "lastCloseAt": None,
        "initializedAt": "2026-01-01T00:00:00Z",
        "lastSyncAt": None,
        "periods": [],
      }
    }
    client = LedgerClient(mock_config)
    cal = client.get_fiscal_calendar(graph_id)
    assert cal is not None
    assert cal.closed_through == "2026-02"
    assert cal.closeable_now is True
    assert cal.fiscal_year_start_month == 1
    assert cal.stranded_obligation_count == 0
    assert cal.reconciling_item_count == 0
    assert cal.reconciling_item_sample == []
    assert cal.settlement_off_account_count == 0

    # A payment that settles a bill off its account is counted and named.
    sample = "2026-03-12: evt_pay settles evt_bill, posts 0.00"
    mock_execute.return_value["fiscalCalendar"].update(
      {
        "closeableNow": False,
        "blockers": ["settlements_off_account"],
        "settlementOffAccountCount": 1,
        "settlementOffAccountSample": [sample],
      }
    )
    blocked = client.get_fiscal_calendar(graph_id)
    assert blocked is not None
    assert blocked.settlement_off_account_count == 1
    assert blocked.settlement_off_account_sample == [sample]

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_fiscal_calendar_names_blocking_obligations(
    self, mock_execute, mock_config, graph_id
  ):
    """A blocked calendar carries the detail needed to act on the blocker.

    `blockers` alone says a close is held but not by what; the sample names
    the schedule so a caller can promote or void it without a second query.
    """
    mock_execute.return_value = {
      "fiscalCalendar": {
        "graphId": graph_id,
        "entityId": None,
        "fiscalYearStartMonth": 1,
        "closedThrough": "2026-02",
        "closeTarget": "2026-03",
        "gapPeriods": 1,
        "catchUpSequence": ["2026-03"],
        "closeableNow": False,
        "blockers": ["stranded_obligations"],
        "pendingObligationCount": 0,
        "pendingObligationSample": [],
        "earliestPendingPeriod": None,
        "strandedObligationCount": 2,
        "strandedObligationSample": [
          {
            "eventId": "evt_1",
            "scheduleId": "str_prepaid",
            "scheduleName": "Prepaid Insurance",
            "period": "2026-03",
          }
        ],
        "reconcilingItemCount": 1,
        "reconcilingItemSample": ["ri_bank_fee_2026-03"],
        "unpostedSourceEventCount": 2,
        "unpostedSourceEventSample": ["evt_3", "INV-1042"],
        "unreconciledAccountCount": 1,
        "unreconciledAccountSample": ["Equipment Loan (statement): unreconciled"],
        "scheduleMismatchCount": 1,
        "scheduleMismatchSample": ["1500 Equipment: ledger 100.00, schedules 90.00"],
        "heldBankLineCount": 0,
        "heldBankLineSample": [],
        "settlementOffAccountCount": 0,
        "settlementOffAccountSample": [],
        "unmappedAccountCount": 0,
        "unmappedAccountSample": [],
        "groupOpenEntities": [],
        "groupPendingAdjustments": [],
        "groupUnexplained": [],
        "groupNotFooting": [],
        "syncStaleDays": None,
        "lastCloseAt": None,
        "initializedAt": "2026-01-01T00:00:00Z",
        "lastSyncAt": None,
        "periods": [],
      }
    }
    client = LedgerClient(mock_config)
    cal = client.get_fiscal_calendar(graph_id)
    assert cal is not None
    assert cal.closeable_now is False
    assert cal.blockers == ["stranded_obligations"]
    assert cal.stranded_obligation_count == 2
    assert cal.stranded_obligation_sample[0].schedule_name == "Prepaid Insurance"
    assert cal.stranded_obligation_sample[0].period == "2026-03"
    assert cal.reconciling_item_count == 1
    assert cal.reconciling_item_sample == ["ri_bank_fee_2026-03"]
    assert cal.unposted_source_event_count == 2
    assert cal.unposted_source_event_sample == ["evt_3", "INV-1042"]


# ── Writes (Operation envelope) ────────────────────────────────────────


@pytest.mark.unit
class TestLedgerWrites:
  @patch("robosystems_client.clients.ledger_client.op_update_entity")
  def test_update_entity_unwraps_envelope(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "update-entity",
      {"id": "ent_1", "name": "New Name", "status": "active"},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.update_entity(graph_id, {"name": "New Name"})
    assert result["name"] == "New Name"
    assert mock_op.called
    assert mock_op.call_args.kwargs["graph_id"] == graph_id

  @patch("robosystems_client.clients.ledger_client.op_update_entity")
  def test_update_entity_raises_on_4xx(self, mock_op, mock_config, graph_id):
    resp = Mock()
    resp.status_code = 400
    resp.parsed = None
    resp.content = b'{"detail":"No fields"}'
    mock_op.return_value = resp
    client = LedgerClient(mock_config)
    with pytest.raises(RuntimeError, match="Update entity failed"):
      client.update_entity(graph_id, {})

  @patch("robosystems_client.clients.ledger_client.op_initialize_ledger")
  def test_initialize_ledger(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "initialize",
      {
        "periods_created": 12,
        "warnings": [],
        "fiscal_calendar": {
          "graph_id": graph_id,
          "fiscal_year_start_month": 1,
          "closed_through": None,
          "close_target": None,
        },
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.initialize_ledger(graph_id, fiscal_year_start_month=1)
    assert result["periods_created"] == 12

  @patch("robosystems_client.clients.ledger_client.op_close_period")
  def test_close_period(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "close-period",
      {
        "period": "2026-03",
        "entries_posted": 5,
        "target_auto_advanced": True,
        "fiscal_calendar": {},
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.close_period(graph_id, "2026-03", allow_stale_sync=True)
    assert result["entries_posted"] == 5
    body = mock_op.call_args.kwargs["body"]
    assert body.period == "2026-03"
    assert body.allow_stale_sync is True
    # Left unset, so the server's default applies.
    assert "allow_unreconciled_accounts" not in body.to_dict()

  @patch("robosystems_client.clients.ledger_client.op_close_period")
  def test_close_period_can_override_the_reconciliation_gate(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "close-period",
      {
        "period": "2026-03",
        "entries_posted": 0,
        "target_auto_advanced": False,
        "fiscal_calendar": {},
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.close_period(graph_id, "2026-03", allow_unreconciled_accounts=True)
    body = mock_op.call_args.kwargs["body"]
    assert body.to_dict()["allow_unreconciled_accounts"] is True
    assert "allow_schedule_mismatches" not in body.to_dict()
    client.close_period(graph_id, "2026-03", allow_schedule_mismatches=True)
    sent = mock_op.call_args.kwargs["body"].to_dict()
    assert sent["allow_schedule_mismatches"] is True
    assert "allow_unreconciled_accounts" not in sent

  @patch("robosystems_client.clients.ledger_client.op_close_period")
  def test_the_group_close_can_override_the_residual_gate(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("close-period", {"period": "2026-03", "fiscal_calendar": {}})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.close_period(
      graph_id, "2026-03", entity_id="ent_cons", allow_unexplained_residuals=True
    )
    body = mock_op.call_args.kwargs["body"].to_dict()
    assert body["allow_unexplained_residuals"] is True
    assert body["entity_id"] == "ent_cons"

  @patch("robosystems_client.clients.ledger_client.op_close_period")
  def test_a_close_can_go_over_held_bank_lines(self, mock_op, mock_config, graph_id):
    envelope = _envelope("close-period", {"period": "2026-03", "fiscal_calendar": {}})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.close_period(graph_id, "2026-03", allow_held_bank_lines=True)
    body = mock_op.call_args.kwargs["body"].to_dict()
    assert body["allow_held_bank_lines"] is True

  @patch("robosystems_client.clients.ledger_client.op_close_period")
  def test_close_period_sends_each_override_it_is_given(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("close-period", {"period": "2026-03", "fiscal_calendar": {}})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.close_period(
      graph_id,
      "2026-03",
      allow_stranded_obligations=True,
      allow_reconciling_items=True,
      allow_unposted_source_events=True,
    )
    sent = mock_op.call_args.kwargs["body"].to_dict()
    assert sent["allow_stranded_obligations"] is True
    assert sent["allow_reconciling_items"] is True
    assert sent["allow_unposted_source_events"] is True
    # The two it was not given stay off the wire.
    assert "allow_stale_sync" not in sent
    assert "allow_unreconciled_accounts" not in sent

  @patch("robosystems_client.clients.ledger_client.op_promote_obligations")
  def test_promote_obligations_leaves_the_default_to_the_server(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "promote-obligations",
      {"classified_count": 2, "dispatched_count": 2, "stranded_count": 1},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.promote_obligations(graph_id)
    assert result["dispatched_count"] == 2
    assert mock_op.call_args.kwargs["graph_id"] == graph_id
    assert mock_op.call_args.kwargs["body"].to_dict() == {}

  @patch("robosystems_client.clients.ledger_client.op_promote_obligations")
  def test_promote_obligations_can_flip_without_drafting(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(_envelope("promote-obligations", {}))
    client = LedgerClient(mock_config)
    client.promote_obligations(graph_id, dispatch_handlers=False)
    assert mock_op.call_args.kwargs["body"].to_dict() == {"dispatch_handlers": False}

  @patch("robosystems_client.clients.ledger_client.op_preview_reconciling_item")
  def test_preview_reconciling_item(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "preview-reconciling-item",
      {"event_id": "evt_1", "default_disposition": "catch_up"},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    plan = client.preview_reconciling_item(graph_id, "evt_1")
    assert plan["default_disposition"] == "catch_up"
    assert mock_op.call_args.kwargs["body"].to_dict() == {"event_id": "evt_1"}

  @patch("robosystems_client.clients.ledger_client.op_resolve_reconciling_item")
  def test_resolve_reconciling_item_takes_the_default_when_given_none(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("resolve-reconciling-item", {"event_id": "evt_1"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.resolve_reconciling_item(graph_id, "evt_1")
    # No disposition and no status: the server picks both.
    assert mock_op.call_args.kwargs["body"].to_dict() == {"event_id": "evt_1"}

  @patch("robosystems_client.clients.ledger_client.op_resolve_reconciling_item")
  def test_resolve_reconciling_item_sends_the_chosen_treatment(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "resolve-reconciling-item", {"event_id": "evt_1", "disposition": "catch_up"}
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.resolve_reconciling_item(
      graph_id,
      "evt_1",
      disposition="catch_up",
      posting_date="2026-09-30",
      status="posted",
      note="Vendor credit arrived late",
    )
    assert result["disposition"] == "catch_up"
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "event_id": "evt_1",
      "disposition": "catch_up",
      "posting_date": "2026-09-30",
      "status": "posted",
      "note": "Vendor credit arrived late",
    }

  @patch("robosystems_client.clients.ledger_client.op_resolve_reconciling_item")
  def test_resolve_reconciling_item_sends_the_previewed_stamp(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("resolve-reconciling-item", {"event_id": "evt_1"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.resolve_reconciling_item(
      graph_id, "evt_1", expected_drift_detected_at="2026-08-21T04:00:00+00:00"
    )
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "event_id": "evt_1",
      "expected_drift_detected_at": "2026-08-21T04:00:00+00:00",
    }

  def test_resolve_reconciling_item_refuses_an_unknown_treatment(
    self, mock_config, graph_id
  ):
    client = LedgerClient(mock_config)
    with pytest.raises(ValueError):
      client.resolve_reconciling_item(graph_id, "evt_1", disposition="ignore")

  @patch("robosystems_client.clients.ledger_client.op_create_information_block")
  def test_create_schedule_carries_the_day_its_cost_was_booked(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("create-information-block", {"structure_id": "str_1"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.create_schedule(
      graph_id,
      name="Insurance policy",
      element_ids=["elem_1"],
      period_start="2026-02-01",
      period_end="2027-01-31",
      monthly_amount=10000,
      debit_element_id="elem_insurance",
      credit_element_id="elem_prepaid",
      booked_on="2026-01-15",
    )
    payload = mock_op.call_args.kwargs["body"].payload.to_dict()
    assert payload["schedule_metadata"]["booked_on"] == "2026-01-15"
    assert "entity_id" not in payload

  @patch("robosystems_client.clients.ledger_client.op_create_information_block")
  def test_create_schedule_for_a_subsidiary(self, mock_op, mock_config, graph_id):
    envelope = _envelope("create-information-block", {"structure_id": "str_1"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.create_schedule(
      graph_id,
      name="Café prepaid rent",
      element_ids=["elem_1"],
      period_start="2026-02-01",
      period_end="2027-01-31",
      monthly_amount=10000,
      debit_element_id="elem_rent",
      credit_element_id="elem_prepaid",
      entity_id="ent_sub",
    )
    payload = mock_op.call_args.kwargs["body"].payload.to_dict()
    assert payload["entity_id"] == "ent_sub"

  @patch("robosystems_client.clients.ledger_client.op_create_information_block")
  def test_create_schedule(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "create-information-block",
      {
        "structure_id": "str_1",
        "name": "Depreciation",
        "taxonomy_id": "tax_dep",
        "total_periods": 36,
        "total_facts": 36,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.create_schedule(
      graph_id,
      name="Depreciation",
      element_ids=["elem_1"],
      period_start="2026-01-01",
      period_end="2028-12-31",
      monthly_amount=100000,
      debit_element_id="elem_depr_exp",
      credit_element_id="elem_accum_depr",
    )
    assert result["total_periods"] == 36
    body = mock_op.call_args.kwargs["body"]
    assert body.block_type == "schedule"

  @patch("robosystems_client.clients.ledger_client.op_auto_map_elements")
  def test_auto_map_elements_returns_ack(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "auto-map-elements", None, status=OperationEnvelopeStatus.PENDING
    )
    mock_op.return_value = _mock_response(envelope, status_code=HTTPStatus.ACCEPTED)
    client = LedgerClient(mock_config)
    ack = client.auto_map_elements(graph_id, "map_1")
    assert ack["operation_id"].startswith("op_")
    assert ack["status"] == OperationEnvelopeStatus.PENDING

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_create_closing_entry(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "create-event-block",
      {
        "id": "evt_1",
        "event_type": "schedule_entry_due",
        "status": "classified",
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.create_closing_entry(
      graph_id, "str_1", "2026-03-31", "2026-03-01", "2026-03-31", memo="Depr"
    )
    assert result["event_type"] == "schedule_entry_due"
    body = mock_op.call_args.kwargs["body"]
    assert body.event_type == "schedule_entry_due"
    assert body.event_category.value == "recognition"
    assert body.source == "schedule"
    assert body.apply_handlers is True
    metadata = body.metadata.to_dict()
    assert metadata["schedule_id"] == "str_1"
    assert metadata["period_start"] == "2026-03-01"
    assert metadata["period_end"] == "2026-03-31"
    assert metadata["posting_date"] == "2026-03-31"
    assert metadata["memo"] == "Depr"

  @patch("robosystems_client.clients.ledger_client.op_build_fact_grid")
  def test_build_fact_grid_dispatches_via_operations(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "build-fact-grid",
      {
        "rows": [
          {"element": "us-gaap:Revenues", "period": "2026-03-31", "value": 1000000},
        ],
        "row_count": 1,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.build_fact_grid(
      graph_id,
      {
        "elements": ["us-gaap:Revenues"],
        "periods": ["2026-03-31"],
        "include_summary": False,
      },
    )
    assert result["row_count"] == 1
    assert result["rows"][0]["value"] == 1000000
    # Body serialized into the generated CreateViewRequest attrs model
    call_kwargs = mock_op.call_args.kwargs
    assert call_kwargs["graph_id"] == graph_id
    body = call_kwargs["body"]
    assert body.elements == ["us-gaap:Revenues"]
    assert body.periods == ["2026-03-31"]
    assert body.include_summary is False


# ── Journal entries ────────────────────────────────────────────────────


@pytest.mark.unit
class TestJournalEntries:
  _LINE_ITEMS = [
    {"element_id": "elem_cash", "debit_amount": 50000, "credit_amount": 0},
    {"element_id": "elem_revenue", "debit_amount": 0, "credit_amount": 50000},
  ]

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_create_journal_entry_basic(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "create-event-block",
      {
        "id": "evt_1",
        "event_type": "journal_entry_recorded",
        "status": "classified",
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.create_journal_entry(
      graph_id,
      posting_date="2026-03-31",
      memo="Q1 revenue",
      line_items=self._LINE_ITEMS,
    )
    assert result["event_type"] == "journal_entry_recorded"
    call_kwargs = mock_op.call_args.kwargs
    assert call_kwargs["graph_id"] == graph_id
    assert call_kwargs["idempotency_key"] is UNSET
    body = call_kwargs["body"]
    assert body.event_type == "journal_entry_recorded"
    assert body.event_category.value == "adjustment"
    assert body.source == "manual"
    assert body.apply_handlers is True
    metadata = body.metadata.to_dict()
    assert metadata["memo"] == "Q1 revenue"
    assert metadata["posting_date"] == "2026-03-31"
    assert len(metadata["line_items"]) == 2
    assert metadata["type"] == "standard"
    assert metadata["status"] == "draft"

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_create_journal_entry_names_its_entity(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(_envelope("create-event-block", {}))
    client = LedgerClient(mock_config)
    client.create_journal_entry(
      graph_id,
      posting_date="2026-03-31",
      memo="Opening balance",
      line_items=self._LINE_ITEMS,
      entity_id="ent_sub",
    )
    assert mock_op.call_args.kwargs["body"].entity_id == "ent_sub"

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_create_journal_entry_tags_a_consolidating_entry(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(_envelope("create-event-block", {}))
    client = LedgerClient(mock_config)
    client.create_journal_entry(
      graph_id,
      posting_date="2026-07-31",
      memo="Intercompany receivable",
      line_items=self._LINE_ITEMS,
      entity_id="ent_cons",
      adjustment_kind="elimination_intercompany",
      adjusts_entity_id="ent_sub",
    )
    metadata = mock_op.call_args.kwargs["body"].metadata.to_dict()
    assert metadata["adjustment_kind"] == "elimination_intercompany"
    assert metadata["adjusts_entity_id"] == "ent_sub"

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_create_journal_entry_sends_no_consolidating_tags_unasked(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(_envelope("create-event-block", {}))
    client = LedgerClient(mock_config)
    client.create_journal_entry(
      graph_id, posting_date="2026-03-31", memo="X", line_items=self._LINE_ITEMS
    )
    metadata = mock_op.call_args.kwargs["body"].metadata.to_dict()
    assert "adjustment_kind" not in metadata
    assert "adjusts_entity_id" not in metadata

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_create_journal_entry_leaves_the_entity_to_the_server(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(_envelope("create-event-block", {}))
    client = LedgerClient(mock_config)
    client.create_journal_entry(
      graph_id, posting_date="2026-03-31", memo="X", line_items=self._LINE_ITEMS
    )
    assert mock_op.call_args.kwargs["body"].entity_id is UNSET

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_create_journal_entry_idempotency_key_forwarded(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "create-event-block",
      {"id": "evt_2", "event_type": "journal_entry_recorded"},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.create_journal_entry(
      graph_id,
      posting_date="2026-03-31",
      memo="retry-safe write",
      line_items=self._LINE_ITEMS,
      idempotency_key="idem-key-abc123",
    )
    assert mock_op.call_args.kwargs["idempotency_key"] == "idem-key-abc123"

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_create_journal_entry_posted_status(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "create-event-block",
      {"id": "evt_3", "event_type": "journal_entry_recorded", "status": "fulfilled"},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.create_journal_entry(
      graph_id,
      posting_date="2025-12-31",
      memo="Historical import",
      line_items=self._LINE_ITEMS,
      status="posted",
    )
    metadata = mock_op.call_args.kwargs["body"].metadata.to_dict()
    assert metadata["status"] == "posted"

  @patch("robosystems_client.clients.ledger_client.op_update_journal_entry")
  def test_update_journal_entry(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "update-journal-entry",
      {"entry_id": "je_1", "memo": "Updated memo", "status": "draft"},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.update_journal_entry(
      graph_id, {"entry_id": "je_1", "memo": "Updated memo"}
    )
    assert result["memo"] == "Updated memo"
    assert mock_op.call_args.kwargs["graph_id"] == graph_id

  @patch("robosystems_client.clients.ledger_client.op_update_journal_entry")
  def test_update_journal_entry_re_tags_lines_in_place(
    self, mock_op, mock_config, graph_id
  ):
    flow = "rs-gaap:ProceedsFromIssuanceOfLongTermDebt"
    envelope = _envelope(
      "update-journal-entry",
      {
        "id": "je_1",
        "status": "posted",
        "line_items": [
          {"id": "li_1", "flow_qname": flow},
          {"id": "li_2", "flow_qname": flow},
        ],
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.update_journal_entry(
      graph_id,
      {"entry_id": "je_1", "line_flows": [{"line_id": "li_2", "flow_qname": flow}]},
    )
    sent = mock_op.call_args.kwargs["body"]
    assert [(f.line_id, f.flow_qname) for f in sent.line_flows] == [("li_2", flow)]
    assert [li["flow_qname"] for li in result["line_items"]] == [flow, flow]

  @patch("robosystems_client.clients.ledger_client.op_delete_journal_entry")
  def test_delete_journal_entry_returns_deleted_sentinel(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("delete-journal-entry", None)
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.delete_journal_entry(graph_id, "je_1")
    assert result == {"deleted": True}
    body = mock_op.call_args.kwargs["body"]
    assert body.entry_id == "je_1"

  @patch("robosystems_client.clients.ledger_client.op_delete_journal_entry")
  def test_delete_journal_entry_returns_result_when_present(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("delete-journal-entry", {"entry_id": "je_1"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.delete_journal_entry(graph_id, "je_1")
    assert result["entry_id"] == "je_1"

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_reverse_journal_entry(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "create-event-block",
      {
        "id": "evt_1",
        "event_type": "journal_entry_reversed",
        "status": "fulfilled",
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.reverse_journal_entry(
      graph_id, "je_1", posting_date="2026-04-01", memo="Reversal of Q1 entry"
    )
    assert result["event_type"] == "journal_entry_reversed"
    body = mock_op.call_args.kwargs["body"]
    assert body.event_type == "journal_entry_reversed"
    assert body.event_category.value == "adjustment"
    metadata = body.metadata.to_dict()
    assert metadata["entry_id"] == "je_1"
    assert metadata["memo"] == "Reversal of Q1 entry"
    assert metadata["posting_date"] == "2026-04-01"

  @patch("robosystems_client.clients.ledger_client.op_record_opening_balance")
  def test_record_opening_balance(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "record-opening-balance",
      {"id": "je_open", "type": "opening", "posting_date": "2025-12-31"},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.record_opening_balance(
      graph_id,
      balances=[
        {"element_id": "elem_cash", "debit_amount": 1500000},
        {"element_id": "elem_loan", "credit_amount": 1000000},
      ],
      equity_element_id="elem_obe",
      entity_id="ent_1",
    )
    assert result["type"] == "opening"
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "balances": [
        {"element_id": "elem_cash", "debit_amount": 1500000},
        {"element_id": "elem_loan", "credit_amount": 1000000},
      ],
      "entity_id": "ent_1",
      "equity_element_id": "elem_obe",
    }

  @patch("robosystems_client.clients.ledger_client.op_propose_consolidation_entries")
  def test_propose_consolidation_entries(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "propose-consolidation-entries",
      {
        "period": "2026-08",
        "consolidation_entity_id": "ent_adj",
        "closed": False,
        "entries": [],
        "replaced": 2,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.propose_consolidation_entries(graph_id, "2026-08")
    assert result["replaced"] == 2
    assert mock_op.call_args.kwargs["body"].to_dict() == {"period": "2026-08"}

  @patch("robosystems_client.clients.ledger_client.op_set_allocation_override")
  def test_set_allocation_override(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "set-allocation-override",
      {"entity_id": "ent_cafe", "period": "2026-08", "amount": 250000},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.set_allocation_override(
      graph_id,
      entity_id="ent_cafe",
      period="2026-08",
      amount=250000,
      basis="Preferred return first",
    )
    assert result["amount"] == 250000
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "entity_id": "ent_cafe",
      "period": "2026-08",
      "amount": 250000,
      "basis": "Preferred return first",
      "clear": False,
    }

  @patch("robosystems_client.clients.ledger_client.op_record_acquisition")
  def test_record_acquisition(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "record-acquisition",
      {"entity_id": "ent_cafe", "consideration": 900000, "goodwill": 165000},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.record_acquisition(
      graph_id,
      entity_id="ent_cafe",
      consideration=900000,
      basis="Purchase agreement",
      allocations=[
        {"concept": "rs-gaap:PropertyPlantAndEquipmentNet", "amount": 50000}
      ],
    )
    assert result["goodwill"] == 165000
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "entity_id": "ent_cafe",
      "consideration": 900000,
      "basis": "Purchase agreement",
      "allocations": [
        {"concept": "rs-gaap:PropertyPlantAndEquipmentNet", "amount": 50000}
      ],
      "confirm_bargain_purchase": False,
    }

  @patch("robosystems_client.clients.ledger_client.op_record_ownership_change")
  def test_record_ownership_change(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "record-ownership-change",
      {
        "entity_id": "ent_cafe",
        "from_pct": 70,
        "to_pct": 80,
        "equity_adjustment": 41750,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.record_ownership_change(
      graph_id,
      entity_id="ent_cafe",
      period="2026-02",
      ownership_pct=80,
      consideration=150000,
      basis="Share purchase agreement",
    )
    assert result["equity_adjustment"] == 41750
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "entity_id": "ent_cafe",
      "period": "2026-02",
      "ownership_pct": 80,
      "consideration": 150000,
      "basis": "Share purchase agreement",
    }

  @patch("robosystems_client.clients.ledger_client.op_record_deconsolidation")
  def test_record_deconsolidation(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "record-deconsolidation",
      {
        "entity_id": "ent_cafe",
        "period": "2026-06",
        "consideration": 6200000,
        "earnings_restored": 2440000,
        "gain_loss": -2443412,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.record_deconsolidation(
      graph_id, entity_id="ent_cafe", consideration=6200000, basis="Sale agreement"
    )
    assert result["gain_loss"] == -2443412
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "entity_id": "ent_cafe",
      "consideration": 6200000,
      "basis": "Sale agreement",
    }


# ── Taxonomy / entity linking ───────────────────────────────────────────


@pytest.mark.unit
class TestLinkEntityTaxonomy:
  @patch("robosystems_client.clients.ledger_client.op_link_entity_taxonomy")
  def test_link_entity_taxonomy_uses_sdk_op(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "link-entity-taxonomy",
      {"taxonomy_id": "tax_coa_1", "basis": "chart_of_accounts", "is_primary": True},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.link_entity_taxonomy(graph_id, taxonomy_id="tax_coa_1")
    assert result["taxonomy_id"] == "tax_coa_1"
    assert mock_op.called
    call_kwargs = mock_op.call_args.kwargs
    assert call_kwargs["graph_id"] == graph_id

  @patch("robosystems_client.clients.ledger_client.op_link_entity_taxonomy")
  def test_link_entity_taxonomy_forwards_all_params(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("link-entity-taxonomy", {"taxonomy_id": "tax_rep_1"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.link_entity_taxonomy(
      graph_id,
      taxonomy_id="tax_rep_1",
      basis="reporting",
      is_primary=False,
      adoption_context="required",
    )
    body = mock_op.call_args.kwargs["body"]
    assert body.taxonomy_id == "tax_rep_1"
    assert body.basis.value == "reporting"
    assert body.is_primary is False
    assert body.adoption_context == "required"

  @patch("robosystems_client.clients.ledger_client.op_link_entity_taxonomy")
  def test_link_entity_taxonomy_raises_on_error(self, mock_op, mock_config, graph_id):
    resp = Mock()
    resp.status_code = 404
    resp.parsed = None
    resp.content = b'{"detail":"entity not found"}'
    mock_op.return_value = resp
    client = LedgerClient(mock_config)
    with pytest.raises(RuntimeError, match="Link entity taxonomy failed"):
      client.link_entity_taxonomy(graph_id, taxonomy_id="tax_missing")


# ── Additional reads (GraphQL) ─────────────────────────────────────────


@pytest.mark.unit
class TestLedgerReadsAdditional:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_summary(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "summary": {
        "graphId": graph_id,
        "entityId": None,
        "accountCount": 120,
        "transactionCount": 500,
        "entryCount": 300,
        "lineItemCount": 900,
        "earliestTransactionDate": "2025-01-01",
        "latestTransactionDate": "2026-03-31",
        "connectionCount": 2,
        "lastSyncAt": None,
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_summary(graph_id)
    assert result is not None
    assert result.graph_id == graph_id
    assert result.account_count == 120
    assert result.transaction_count == 500
    assert result.last_sync_at is None

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_summary_returns_none_when_missing(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"summary": None}
    client = LedgerClient(mock_config)
    assert client.get_summary(graph_id) is None

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_account_tree(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "accountTree": {
        "totalAccounts": 3,
        "roots": [
          {
            "id": "acc_1",
            "code": "1000",
            "name": "Assets",
            "trait": "asset",
            "accountType": None,
            "balanceType": "debit",
            "depth": 0,
            "isActive": True,
            "children": [],
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_account_tree(graph_id)
    assert result is not None
    assert result.total_accounts == 3
    assert result.roots[0].code == "1000"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_account_rollups(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "accountRollups": {
        "mappingId": "map_1",
        "mappingName": "CoA → GAAP",
        "totalMapped": 80,
        "totalUnmapped": 5,
        "groups": [],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_account_rollups(
      graph_id, mapping_id="map_1", start_date="2026-01-01", end_date="2026-03-31"
    )
    assert result is not None
    assert result.total_mapped == 80
    variables = mock_execute.call_args[0][2]
    assert variables["mappingId"] == "map_1"
    assert variables["startDate"] == "2026-01-01"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_transactions(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "transactions": {
        "transactions": [
          {
            "id": "tx_1",
            "number": "INV-001",
            "type": "invoice",
            "category": None,
            "amount": 100000,
            "currency": "USD",
            "date": "2026-03-15",
            "dueDate": None,
            "merchantName": None,
            "referenceNumber": None,
            "description": "Q1 invoice",
            "source": "qb",
            "status": "open",
          }
        ],
        "pagination": {"total": 1, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    result = client.list_transactions(
      graph_id, type="invoice", start_date="2026-01-01", end_date="2026-03-31"
    )
    assert result is not None
    assert len(result.transactions) == 1
    assert result.transactions[0].id == "tx_1"
    variables = mock_execute.call_args[0][2]
    assert variables["type"] == "invoice"
    assert variables["startDate"] == "2026-01-01"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_journal_entries_returns_standalone_entries(
    self, mock_execute, mock_config, graph_id
  ):
    """An entry with no parent transaction round-trips through the facade.

    That shape is why the read exists: schedule-derived closing entries
    carry no `transaction_id`, so they appear in no transaction listing.
    """
    mock_execute.return_value = {
      "journalEntries": {
        "entries": [
          {
            "id": "je_1",
            "number": None,
            "transactionId": None,
            "type": "adjusting",
            "status": "posted",
            "postingDate": "2026-07-31",
            "memo": "MacBook depreciation",
            "provenance": "schedule_derived",
            "sourceStructureId": "struct_1",
            "sourceStructureName": "MacBook Pro Depreciation",
            "triggeredByEventId": None,
            "triggeredByEventType": None,
            "reversalOf": None,
            "postedAt": "2026-08-01T12:00:00",
            "totalDebit": 42.41,
            "totalCredit": 42.41,
            "balanced": True,
            "lineItems": [
              {
                "id": "li_1",
                "accountId": "el_1",
                "accountName": "Depreciation Expense",
                "accountCode": "6100",
                "debitAmount": 42.41,
                "creditAmount": 0.0,
                "description": None,
                "lineOrder": 1,
                "flowQname": None,
                "dimensions": [],
              }
            ],
          }
        ],
        "pagination": {"total": 1, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    result = client.list_journal_entries(
      graph_id, start_date="2026-07-01", end_date="2026-07-31", status="posted"
    )
    assert result is not None
    assert len(result.entries) == 1
    entry = result.entries[0]
    assert entry.id == "je_1"
    # None means standalone, not missing data.
    assert entry.transaction_id is None
    assert entry.source_structure_name == "MacBook Pro Depreciation"
    assert entry.balanced is True
    variables = mock_execute.call_args[0][2]
    assert variables["startDate"] == "2026-07-01"
    assert variables["status"] == "posted"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_journal_entries_binds_every_filter(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {
      "journalEntries": {
        "entries": [],
        "pagination": {"total": 0, "limit": 25, "offset": 50, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    client.list_journal_entries(
      graph_id,
      start_date="2026-07-01",
      end_date="2026-07-31",
      status="posted",
      type="closing",
      provenance="schedule_derived",
      transaction_id="txn_1",
      limit=25,
      offset=50,
    )
    variables = mock_execute.call_args[0][2]
    assert variables["type"] == "closing"
    assert variables["provenance"] == "schedule_derived"
    assert variables["transactionId"] == "txn_1"
    assert variables["limit"] == 25
    assert variables["offset"] == 50

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_transaction(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "transaction": {
        "id": "tx_1",
        "number": "INV-001",
        "type": "invoice",
        "category": None,
        "amount": 100000,
        "currency": "USD",
        "date": "2026-03-15",
        "dueDate": None,
        "merchantName": None,
        "referenceNumber": None,
        "description": None,
        "source": "qb",
        "sourceId": None,
        "status": "open",
        "postedAt": None,
        "entries": [],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_transaction(graph_id, "tx_1")
    assert result is not None
    assert result.id == "tx_1"
    variables = mock_execute.call_args[0][2]
    assert variables["transactionId"] == "tx_1"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_event_blocks(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "eventBlocks": [
        {
          "id": "evt_1",
          "eventType": "invoice_issued",
          "eventCategory": "sales",
          "eventClass": "economic",
          "status": "captured",
          "occurredAt": "2026-03-15T00:00:00Z",
          "effectiveAt": None,
          "source": "quickbooks",
          "externalId": "Invoice_9",
          "externalUrl": None,
          "amount": 10800,
          "currency": "USD",
          "description": None,
          "metadata": {"qb_txn_type": "Invoice"},
          "dimensionIds": [],
          "agentId": "agt_1",
          "resourceType": None,
          "resourceElementId": None,
          "replacedByEventId": None,
          "replacesEventId": None,
          "obligatedByEventId": None,
          "dischargesEventId": None,
          "documentId": None,
          "createdAt": "2026-03-15T12:00:00Z",
          "createdBy": "user_1",
        }
      ]
    }
    client = LedgerClient(mock_config)
    result = client.list_event_blocks(
      graph_id, event_type="invoice_issued", status="captured"
    )
    assert len(result) == 1
    assert result[0].id == "evt_1"
    assert result[0].agent_id == "agt_1"
    variables = mock_execute.call_args[0][2]
    assert variables["eventType"] == "invoice_issued"
    assert variables["status"] == "captured"
    # Left unset, the filter is not sent at all.
    assert "isReconcilingItem" not in variables

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_event_blocks_narrows_to_reconciling_items(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"eventBlocks": []}
    client = LedgerClient(mock_config)
    client.list_event_blocks(graph_id, is_reconciling_item=True)
    query, variables = mock_execute.call_args[0][1:3]
    assert variables["isReconcilingItem"] is True
    assert "isReconcilingItem: $isReconcilingItem" in query

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_event_blocks_finds_the_event_a_source_sent(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"eventBlocks": []}
    client = LedgerClient(mock_config)
    client.list_event_blocks(graph_id, source="netsuite-uk", external_id="JE-1")
    query, variables = mock_execute.call_args[0][1:3]
    assert variables["source"] == "netsuite-uk"
    assert variables["externalId"] == "JE-1"
    assert "externalId: $externalId" in query

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_event_block(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "eventBlock": {
        "id": "evt_1",
        "eventType": "invoice_issued",
        "eventCategory": "sales",
        "eventClass": "economic",
        "status": "captured",
        "occurredAt": "2026-03-15T00:00:00Z",
        "effectiveAt": None,
        "source": "quickbooks",
        "externalId": "Invoice_9",
        "externalUrl": None,
        "amount": 10800,
        "currency": "USD",
        "description": None,
        "metadata": {},
        "dimensionIds": [],
        "agentId": "agt_1",
        "resourceType": None,
        "resourceElementId": None,
        "replacedByEventId": None,
        "replacesEventId": None,
        "obligatedByEventId": None,
        "dischargesEventId": None,
        "documentId": "doc_inv_9",
        "createdAt": "2026-03-15T12:00:00Z",
        "createdBy": "user_1",
        "triggeredEntries": [
          {
            "id": "je_1",
            "number": None,
            "type": "standard",
            "status": "posted",
            "postingDate": "2026-03-15",
            "memo": None,
            "provenance": "event_handler",
            "totalDebit": 500.0,
            "totalCredit": 500.0,
            "lineItems": [],
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_event_block(graph_id, "evt_1")
    assert result is not None
    assert result.id == "evt_1"
    assert result.document_id == "doc_inv_9"
    assert [entry.id for entry in result.triggered_entries] == ["je_1"]
    variables = mock_execute.call_args[0][2]
    assert variables["id"] == "evt_1"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_event_block_returns_none_when_missing(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"eventBlock": None}
    client = LedgerClient(mock_config)
    assert client.get_event_block(graph_id, "evt_missing") is None

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_agents(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "agents": [
        {
          "id": "agt_1",
          "agentType": "customer",
          "name": "Amy's Bird Sanctuary",
          "legalName": None,
          "taxId": None,
          "registrationNumber": None,
          "duns": None,
          "lei": None,
          "email": "birds@intuit.com",
          "phone": "(650) 555-3311",
          "address": None,
          "source": "quickbooks",
          "externalId": "1",
          "isActive": True,
          "is1099Recipient": False,
          "createdAt": "2026-03-15T12:00:00Z",
          "updatedAt": "2026-03-15T12:00:00Z",
          "createdBy": "user_1",
          "classification": None,
          "classifications": [],
        }
      ]
    }
    client = LedgerClient(mock_config)
    result = client.list_agents(graph_id, agent_type="customer")
    assert len(result) == 1
    assert result[0].agent_type == "customer"
    variables = mock_execute.call_args[0][2]
    assert variables["agentType"] == "customer"
    assert variables["isActive"] is True

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_agent(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "agent": {
        "id": "agt_1",
        "agentType": "customer",
        "name": "Amy's Bird Sanctuary",
        "legalName": None,
        "taxId": None,
        "registrationNumber": None,
        "duns": None,
        "lei": None,
        "email": None,
        "phone": None,
        "address": None,
        "source": "quickbooks",
        "externalId": "1",
        "isActive": True,
        "is1099Recipient": False,
        "createdAt": "2026-03-15T12:00:00Z",
        "updatedAt": "2026-03-15T12:00:00Z",
        "createdBy": "user_1",
        "classification": {
          "entityId": "ent_parent",
          "elementId": "elem_payroll",
          "accountName": "Payroll",
          "mode": "suggest",
          "confirmations": 7,
          "overrides": 1,
          "setBy": "user_1",
          "setAt": "2026-10-10T00:00:00Z",
          "learnedFrom": "evt_1",
        },
        "classifications": [
          {
            "entityId": "ent_parent",
            "elementId": "elem_payroll",
            "accountName": "Payroll",
            "mode": "suggest",
            "confirmations": 7,
            "overrides": 1,
            "setBy": "user_1",
            "setAt": "2026-10-10T00:00:00Z",
            "learnedFrom": "evt_1",
          },
          {
            "entityId": "ent_sub",
            "elementId": "elem_sub_payroll",
            "accountName": "Sub payroll",
            "mode": "suggest",
            "confirmations": 2,
            "overrides": 0,
            "setBy": "user_1",
            "setAt": "2026-10-19T00:00:00Z",
            "learnedFrom": "evt_2",
          },
        ],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_agent(graph_id, "agt_1")
    assert result is not None
    assert result.id == "agt_1"
    assert result.classification is not None
    assert (
      result.classification.account_name,
      result.classification.confirmations,
    ) == ("Payroll", 7)
    assert [(c.entity_id, c.account_name) for c in result.classifications] == [
      ("ent_parent", "Payroll"),
      ("ent_sub", "Sub payroll"),
    ]
    variables = mock_execute.call_args[0][2]
    assert variables["id"] == "agt_1"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_mapped_trial_balance(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "mappedTrialBalance": {
        "mappingId": "map_1",
        "totalDebits": 0,
        "totalCredits": 500000,
        "rows": [
          {
            "reportingElementId": "elem_rev",
            "qname": "us-gaap:Revenues",
            "reportingName": "Revenues",
            "trait": "income",
            "balanceType": "credit",
            "totalDebits": 0,
            "totalCredits": 500000,
            "netBalance": 500000,
            "partOf": None,
          },
          {
            "reportingElementId": "elem_product",
            "qname": "rs-gaap:ProductRevenue",
            "reportingName": "Product Revenue",
            "trait": "income",
            "balanceType": "credit",
            "totalDebits": 0,
            "totalCredits": 300000,
            "netBalance": 300000,
            "partOf": "us-gaap:Revenues",
          },
        ],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_mapped_trial_balance(
      graph_id, "map_1", start_date="2026-01-01", end_date="2026-03-31"
    )
    assert result is not None
    assert result.mapping_id == "map_1"
    assert len(result.rows) == 2
    # The part's accounts are already in its anchor's row, so the response's
    # totals count them once and the rows' own sum does not.
    assert result.rows[1].part_of == "us-gaap:Revenues"
    assert result.total_credits == 500000
    assert sum(row.total_credits for row in result.rows) == 800000
    variables = mock_execute.call_args[0][2]
    assert variables["mappingId"] == "map_1"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_reporting_taxonomy(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "reportingTaxonomy": {
        "id": "tax_usgaap",
        "name": "US GAAP",
        "description": None,
        "taxonomyType": "reporting",
        "version": "2024",
        "standard": "us-gaap",
        "namespaceUri": "http://fasb.org/us-gaap/2024",
        "isShared": True,
        "isActive": True,
        "isLocked": True,
        "sourceTaxonomyId": None,
        "targetTaxonomyId": None,
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_reporting_taxonomy(graph_id)
    assert result is not None
    assert result.standard == "us-gaap"
    assert result.is_locked is True

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_taxonomies(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "taxonomies": {
        "taxonomies": [
          {
            "id": "tax_coa_1",
            "name": "My CoA",
            "description": None,
            "taxonomyType": "chart_of_accounts",
            "version": None,
            "standard": None,
            "namespaceUri": None,
            "isShared": False,
            "isActive": True,
            "isLocked": False,
            "sourceTaxonomyId": None,
            "targetTaxonomyId": None,
          }
        ]
      }
    }
    client = LedgerClient(mock_config)
    result = client.list_taxonomies(graph_id, taxonomy_type="chart_of_accounts")
    assert len(result) == 1
    assert result[0].taxonomy_type == "chart_of_accounts"
    variables = mock_execute.call_args[0][2]
    assert variables["taxonomyType"] == "chart_of_accounts"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_elements(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "elements": {
        "elements": [
          {
            "id": "elem_1",
            "code": "1000",
            "name": "Cash",
            "description": None,
            "qname": None,
            "namespace": None,
            "trait": "asset",
            "subClassification": None,
            "balanceType": "debit",
            "periodType": "instant",
            "isAbstract": False,
            "elementType": "account",
            "source": "native",
            "taxonomyId": "tax_coa_1",
            "parentId": None,
            "depth": 0,
            "isActive": True,
            "externalId": None,
            "externalSource": None,
          }
        ],
        "pagination": {"total": 1, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    result = client.list_elements(
      graph_id, taxonomy_id="tax_coa_1", classification="asset"
    )
    assert result is not None
    assert len(result.elements) == 1
    assert result.elements[0].balance_type == "debit"
    variables = mock_execute.call_args[0][2]
    assert variables["taxonomyId"] == "tax_coa_1"
    assert variables["classification"] == "asset"
    assert variables["includeInactive"] is False

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_unmapped_elements(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "unmappedElements": [
        {
          "id": "elem_2",
          "code": "4500",
          "name": "Other Revenue",
          "trait": "income",
          "balanceType": "credit",
          "externalSource": "qb",
          "suggestedTargets": [
            {
              "elementId": "elem_rev",
              "qname": "us-gaap:Revenues",
              "name": "Revenues",
              "confidence": 0.9,
            }
          ],
          "netsAgainst": None,
        }
      ]
    }
    client = LedgerClient(mock_config)
    result = client.list_unmapped_elements(graph_id, mapping_id="map_1")
    assert len(result) == 1
    assert result[0].code == "4500"
    assert result[0].suggested_targets[0].confidence == 0.9
    assert result[0].nets_against is None
    variables = mock_execute.call_args[0][2]
    assert variables["mappingId"] == "map_1"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_unmapped_elements_names_the_concept_a_contra_nets_against(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {
      "unmappedElements": [
        {
          "id": "elem_3",
          "code": "1420",
          "name": "Accumulated Amortization",
          "trait": "contraAsset",
          "balanceType": "credit",
          "externalSource": "qb",
          "suggestedTargets": [],
          "netsAgainst": {
            "elementId": "elem_intangibles",
            "qname": "rs-gaap:IntangibleAssetsNetExcludingGoodwill",
            "name": "Intangible Assets, Net (Excluding Goodwill)",
            "confidence": None,
          },
        }
      ]
    }
    client = LedgerClient(mock_config)
    (contra,) = client.list_unmapped_elements(graph_id)
    assert contra.nets_against is not None
    assert contra.nets_against.qname == "rs-gaap:IntangibleAssetsNetExcludingGoodwill"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_structures(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "structures": {
        "structures": [
          {
            "id": "str_1",
            "name": "Income Statement",
            "description": None,
            "blockType": "income_statement",
            "taxonomyId": "tax_usgaap",
            "isActive": True,
            "framework": None,
          }
        ]
      }
    }
    client = LedgerClient(mock_config)
    result = client.list_structures(graph_id, block_type="income_statement")
    assert len(result) == 1
    assert result[0].block_type == "income_statement"
    variables = mock_execute.call_args[0][2]
    assert variables["blockType"] == "income_statement"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_mapping(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "mapping": {
        "id": "map_1",
        "name": "CoA → GAAP",
        "blockType": "coa_mapping",
        "taxonomyId": "tax_usgaap",
        "totalAssociations": 2,
        "associations": [
          {
            "id": "assoc_1",
            "structureId": "map_1",
            "fromElementId": "elem_cash",
            "fromElementName": "Cash",
            "fromElementQname": None,
            "toElementId": "elem_rev",
            "toElementName": "Revenues",
            "toElementQname": "us-gaap:Revenues",
            "associationType": "mapping",
            "orderValue": 0,
            "weight": 1.0,
            "confidence": 1.0,
            "suggestedBy": None,
            "approvedBy": None,
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_mapping(graph_id, "map_1")
    assert result is not None
    assert result.total_associations == 2
    assert len(result.associations) == 1
    variables = mock_execute.call_args[0][2]
    assert variables["mappingId"] == "map_1"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_mapping_coverage(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "mappingCoverage": {
        "mappingId": "map_1",
        "totalCoaElements": 100,
        "mappedCount": 80,
        "unmappedCount": 20,
        "coveragePercent": 80.0,
        "highConfidence": 70,
        "mediumConfidence": 10,
        "lowConfidence": 0,
        "unreachableCount": 1,
        "unreachable": [
          {
            "coaElementId": "elem_1",
            "coaQname": "coa:6100",
            "coaCode": "6100",
            "coaName": "Rent",
            "targetElementId": "elem_9",
            "targetQname": "rs-gaap:Orphan",
            "targetName": "Orphan",
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_mapping_coverage(graph_id, "map_1")
    assert result is not None
    assert result.coverage_percent == 80.0
    assert result.unmapped_count == 20
    assert result.unreachable_count == 1
    assert result.unreachable[0].coa_code == "6100"
    assert result.unreachable[0].target_qname == "rs-gaap:Orphan"
    assert "unreachableCount" in mock_execute.call_args[0][1]
    variables = mock_execute.call_args[0][2]
    assert variables["mappingId"] == "map_1"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_information_blocks(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "informationBlocks": [
        {
          "id": "str_sched_1",
          "blockType": "schedule",
          "name": "Depreciation",
          "displayName": "Schedule",
          "category": "Close",
          "taxonomyId": "tax_01",
          "taxonomyName": "My CoA",
          "entityId": "ent_parent",
          "informationModel": {
            "conceptArrangement": "roll_forward",
            "memberArrangement": None,
          },
          "artifact": {
            "topic": None,
            "rendererNote": None,
            "template": None,
            "mechanics": {
              "kind": "closing_entry_generator",
              "entryTemplate": {},
              "scheduleMetadata": {},
              "periodsWithEntries": 3,
            },
          },
          "elements": [],
          "connections": [],
          "facts": [],
          "rules": [],
          "factSet": None,
          "verificationResults": [],
          "verificationSummary": None,
          "view": {"rendering": None, "chart": None},
        }
      ]
    }
    client = LedgerClient(mock_config)
    result = client.list_information_blocks(graph_id, block_type="schedule")
    assert len(result) == 1
    assert result[0].id == "str_sched_1"
    assert result[0].block_type == "schedule"
    assert result[0].taxonomy_name == "My CoA"
    variables = mock_execute.call_args[0][2]
    assert variables["blockType"] == "schedule"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_information_block_summaries(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "informationBlockSummaries": [
        {
          "id": "str_sched_1",
          "blockType": "schedule",
          "name": "Depreciation",
          "displayName": "Schedule",
          "category": "Close",
          "taxonomyId": "tax_01",
          "taxonomyName": "My CoA",
          "entityId": "ent_parent",
          "factCount": 12,
          "connectionCount": 3,
        }
      ]
    }
    client = LedgerClient(mock_config)
    result = client.list_information_block_summaries(graph_id, limit=200)
    assert len(result) == 1
    assert result[0].id == "str_sched_1"
    assert result[0].block_type == "schedule"
    assert (result[0].fact_count, result[0].connection_count) == (12, 3)
    assert not hasattr(result[0], "facts")
    variables = mock_execute.call_args[0][2]
    assert variables["limit"] == 200

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_information_block(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "informationBlock": {
        "id": "struct_sched_1",
        "blockType": "schedule",
        "name": "Depreciation",
        "displayName": "Schedule",
        "category": "Close",
        "taxonomyId": None,
        "taxonomyName": None,
        "entityId": "ent_parent",
        "informationModel": {
          "conceptArrangement": "roll_forward",
          "memberArrangement": None,
        },
        "artifact": {
          "topic": None,
          "rendererNote": None,
          "template": None,
          "mechanics": {"kind": "closing_entry_generator"},
        },
        "elements": [],
        "connections": [],
        "facts": [
          {
            "id": "fact_1",
            "elementId": "elem_depr",
            "value": 100000,
            "textValue": None,
            "factType": "numeric",
            "contentType": None,
            "periodStart": "2026-01-01",
            "periodEnd": "2026-01-31",
            "periodType": "duration",
            "unit": "USD",
            "factScope": "in_scope",
            "factSetId": None,
            "provenance": None,
            "frozenAt": None,
          }
        ],
        "rules": [],
        "factSet": None,
        "verificationResults": [],
        "verificationSummary": None,
        "view": {"rendering": None, "chart": None},
      }
    }
    client = LedgerClient(mock_config)
    block = client.get_information_block(graph_id, "struct_sched_1")
    assert block is not None
    assert block.id == "struct_sched_1"
    assert block.block_type == "schedule"
    assert block.facts[0].value == 100000
    variables = mock_execute.call_args[0][2]
    assert variables["id"] == "struct_sched_1"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_information_block_returns_none_when_missing(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"informationBlock": None}
    client = LedgerClient(mock_config)
    assert client.get_information_block(graph_id, "struct_missing") is None

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_period_close_status(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "periodCloseStatus": {
        "fiscalPeriodStart": "2026-03-01",
        "fiscalPeriodEnd": "2026-03-31",
        "periodStatus": "open",
        "totalDraft": 2,
        "totalPosted": 0,
        "schedules": [],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_period_close_status(graph_id, "2026-03-01", "2026-03-31")
    assert result is not None
    assert result.period_status == "open"
    assert result.total_draft == 2
    variables = mock_execute.call_args[0][2]
    assert variables["periodStart"] == "2026-03-01"
    assert variables["periodEnd"] == "2026-03-31"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_period_drafts(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "periodDrafts": {
        "period": "2026-03",
        "periodStart": "2026-03-01",
        "periodEnd": "2026-03-31",
        "draftCount": 1,
        "totalDebit": 100000,
        "totalCredit": 100000,
        "allBalanced": True,
        "qbWritebackConnectionId": None,
        "qbWritePolicy": None,
        "qbPublishCount": 0,
        "localOnlyCount": 1,
        "drafts": [],
      }
    }
    client = LedgerClient(mock_config)
    result = client.list_period_drafts(graph_id, "2026-03")
    assert result is not None
    assert result.all_balanced is True
    assert result.draft_count == 1
    variables = mock_execute.call_args[0][2]
    assert variables["period"] == "2026-03"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_closing_book_structures(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "closingBookStructures": {
        "hasData": True,
        "categories": [
          {
            "label": "Schedules",
            "items": [
              {
                "id": "str_1",
                "name": "Depreciation",
                "itemType": "schedule",
                "blockType": "schedule",
                "reportId": None,
                "status": None,
              }
            ],
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    result = client.get_closing_book_structures(graph_id)
    assert result is not None
    assert result.has_data is True
    assert len(result.categories) == 1
    assert result.categories[0].label == "Schedules"


# ── Association ops ─────────────────────────────────────────────────────


@pytest.mark.unit
class TestAssociationOps:
  @patch("robosystems_client.clients.ledger_client.op_create_mapping_association")
  def test_create_mapping_association(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "create-mapping-association",
      {"association_id": "assoc_1", "confidence": 1.0},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.create_mapping_association(
      graph_id,
      mapping_id="map_1",
      from_element_id="elem_cash",
      to_element_id="elem_rev",
      confidence=0.95,
    )
    assert result["association_id"] == "assoc_1"
    body = mock_op.call_args.kwargs["body"]
    assert body.mapping_id == "map_1"
    assert body.from_element_id == "elem_cash"
    assert body.confidence == 0.95

  @patch("robosystems_client.clients.ledger_client.op_delete_mapping_association")
  def test_delete_mapping_association_returns_sentinel(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("delete-mapping-association", None)
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.delete_mapping_association(graph_id, "map_1", "assoc_1")
    assert result == {"deleted": True}
    body = mock_op.call_args.kwargs["body"]
    assert body.mapping_id == "map_1"
    assert body.association_id == "assoc_1"

  @patch("robosystems_client.clients.ledger_client.op_confirm_mapping_association")
  def test_confirm_mapping_association_stamps_the_reviewer(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "confirm-mapping-association",
      {"id": "assoc_1", "approved_by": "user_1", "confidence": 0.72},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.confirm_mapping_association(graph_id, "map_1", "assoc_1")
    assert result["approved_by"] == "user_1"
    body = mock_op.call_args.kwargs["body"]
    assert body.mapping_id == "map_1"
    assert body.association_id == "assoc_1"
    assert mock_op.call_args.kwargs["graph_id"] == graph_id


# ── Schedule additional ops ─────────────────────────────────────────────


@pytest.mark.unit
class TestScheduleAdditionalOps:
  @patch("robosystems_client.clients.ledger_client.op_update_information_block")
  def test_update_schedule(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "update-information-block",
      {"structure_id": "str_sched_1", "name": "Renamed Schedule"},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.update_schedule(
      graph_id, "str_sched_1", {"name": "Renamed Schedule"}
    )
    assert result["name"] == "Renamed Schedule"
    assert mock_op.call_args.kwargs["graph_id"] == graph_id
    body = mock_op.call_args.kwargs["body"]
    assert body.block_type == "schedule"

  @patch("robosystems_client.clients.ledger_client.op_delete_information_block")
  def test_delete_schedule_returns_sentinel(self, mock_op, mock_config, graph_id):
    envelope = _envelope("delete-information-block", None)
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.delete_schedule(graph_id, "str_sched_1")
    assert result == {"deleted": True}
    body = mock_op.call_args.kwargs["body"]
    assert body.block_type == "schedule"

  @patch("robosystems_client.clients.ledger_client.op_delete_information_block")
  def test_delete_schedule_returns_result_when_present(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("delete-information-block", {"structure_id": "str_sched_1"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.delete_schedule(graph_id, "str_sched_1")
    assert result["structure_id"] == "str_sched_1"

  @patch("robosystems_client.clients.ledger_client.op_rebuild_schedule")
  def test_rebuild_schedule(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "rebuild-schedule",
      {
        "structure_id": "str_sched_1",
        "name": "Depreciation",
        "taxonomy_id": "tax_dep",
        "total_periods": 36,
        "total_facts": 36,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.rebuild_schedule(graph_id, "str_sched_1")
    assert result["total_facts"] == 36
    assert mock_op.call_args.kwargs["graph_id"] == graph_id
    body = mock_op.call_args.kwargs["body"]
    assert body.structure_id == "str_sched_1"
    assert mock_op.call_args.kwargs["idempotency_key"] is UNSET

  @patch("robosystems_client.clients.ledger_client.op_rebuild_schedule")
  def test_rebuild_schedule_passes_idempotency_key(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "rebuild-schedule",
      {
        "structure_id": "str_sched_1",
        "name": "Depreciation",
        "taxonomy_id": "tax_dep",
        "total_periods": 36,
        "total_facts": 36,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.rebuild_schedule(graph_id, "str_sched_1", idempotency_key="key-123")
    assert mock_op.call_args.kwargs["idempotency_key"] == "key-123"

  # ── Period close additional ops ─────────────────────────────────────────

  @patch("robosystems_client.clients.ledger_client.op_create_information_block")
  def test_create_schedule_with_a_custom_curve(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope("create-information-block", {"id": "str_curve"})
    )
    client = LedgerClient(mock_config)
    client.create_schedule(
      graph_id,
      name="Software licence",
      element_ids=["elem_exp", "elem_prepaid"],
      period_start="2026-01-01",
      period_end="2026-03-31",
      debit_element_id="elem_exp",
      credit_element_id="elem_prepaid",
      method="custom",
      original_amount=30000,
      periodic_amounts=[10000, 10000, 10000],
    )
    payload = mock_op.call_args.kwargs["body"].payload.to_dict()
    assert "monthly_amount" not in payload
    assert payload["schedule_metadata"]["method"] == "custom"
    assert payload["schedule_metadata"]["original_amount"] == 30000
    assert payload["schedule_metadata"]["periodic_amounts"] == [10000, 10000, 10000]

  @patch("robosystems_client.clients.ledger_client.op_create_information_block")
  def test_create_schedule_as_a_loan(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope("create-information-block", {"id": "str_loan"})
    )
    client = LedgerClient(mock_config)
    client.create_schedule(
      graph_id,
      name="Line of credit",
      element_ids=["elem_interest", "elem_accrued", "elem_note"],
      period_start="2026-08-01",
      period_end="2027-07-31",
      debit_element_id="elem_interest",
      credit_element_id="elem_accrued",
      method="effective_interest",
      loan_terms={
        "principal": 8_000_000,
        "annual_rate": 0.099,
        "start_date": "2026-08-05",
        "day_count": "actual/360",
        "interest_only": True,
        "note_element_id": "elem_note",
      },
      legs=[
        {"element_id": "elem_interest", "side": "debit", "amount_source": "interest"},
        {"element_id": "elem_accrued", "side": "credit", "amount_source": "interest"},
      ],
    )
    payload = mock_op.call_args.kwargs["body"].payload.to_dict()
    assert "monthly_amount" not in payload
    terms = payload["schedule_metadata"]["loan_terms"]
    assert terms["principal"] == 8_000_000
    assert terms["annual_rate"] == 0.099
    assert terms["start_date"] == "2026-08-05"
    assert terms["day_count"] == "actual/360"
    assert terms["interest_only"] is True
    assert terms["note_element_id"] == "elem_note"
    legs = payload["entry_template"]["legs"]
    assert [leg["element_id"] for leg in legs] == ["elem_interest", "elem_accrued"]
    assert [leg["side"] for leg in legs] == ["debit", "credit"]
    assert {leg["amount_source"] for leg in legs} == {"interest"}

  @patch("robosystems_client.clients.ledger_client.op_preview_schedule")
  def test_preview_schedule_sends_the_definition_and_what_it_replaces(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(
      _envelope(
        "preview-schedule",
        {
          "envelope": {"id": "struct_preview", "name": "Line of credit"},
          "roll_forward": [
            {
              "period_start": "2026-08-01",
              "period_end": "2026-08-31",
              "opening": 80000.0,
              "amount": 594.0,
              "closing": 80000.0,
              "scope": "historical",
              "interest": 594.0,
            }
          ],
          "warnings": [],
          "replaces": {
            "structure_id": "str_old",
            "name": "Old line",
            "posted_entry_count": 0,
            "path": "rebuild",
          },
        },
      )
    )
    client = LedgerClient(mock_config)
    result = client.preview_schedule(
      graph_id,
      name="Line of credit",
      element_ids=["elem_interest", "elem_accrued", "elem_note"],
      period_start="2026-08-01",
      period_end="2027-07-31",
      debit_element_id="elem_interest",
      credit_element_id="elem_accrued",
      method="effective_interest",
      loan_terms={
        "principal": 8_000_000,
        "annual_rate": 0.099,
        "start_date": "2026-08-05",
        "day_count": "actual/360",
        "interest_only": True,
        "note_element_id": "elem_note",
      },
      legs=[
        {"element_id": "elem_interest", "side": "debit", "amount_source": "interest"},
        {"element_id": "elem_accrued", "side": "credit", "amount_source": "interest"},
      ],
      replaces_structure_id="str_old",
    )
    assert result["roll_forward"][0]["amount"] == 594.0
    assert result["replaces"]["path"] == "rebuild"
    assert mock_op.call_args.kwargs["graph_id"] == graph_id
    body = mock_op.call_args.kwargs["body"].to_dict()
    assert body["replaces_structure_id"] == "str_old"
    assert body["schedule_metadata"]["loan_terms"]["annual_rate"] == 0.099
    assert body["entry_template"]["legs"][0]["amount_source"] == "interest"

  @patch("robosystems_client.clients.ledger_client.op_preview_schedule")
  def test_preview_schedule_omits_what_was_not_asked(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(
      _envelope("preview-schedule", {"envelope": {}, "roll_forward": []})
    )
    client = LedgerClient(mock_config)
    client.preview_schedule(
      graph_id,
      name="Prepaid rent",
      element_ids=["elem_rent", "elem_prepaid"],
      period_start="2026-01-01",
      period_end="2026-12-31",
      monthly_amount=100000,
      debit_element_id="elem_rent",
      credit_element_id="elem_prepaid",
    )
    body = mock_op.call_args.kwargs["body"].to_dict()
    assert body["monthly_amount"] == 100000
    assert "replaces_structure_id" not in body
    assert "schedule_metadata" not in body
    assert "legs" not in body["entry_template"]

  @patch("robosystems_client.clients.ledger_client.op_rebuild_schedule")
  def test_rebuild_schedule_saves_an_edited_definition(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(
      _envelope(
        "rebuild-schedule", {"structure_id": "str_sched_1", "total_periods": 18}
      )
    )
    client = LedgerClient(mock_config)
    client.rebuild_schedule(
      graph_id,
      "str_sched_1",
      period_end="2027-06-30",
      monthly_amount=12500,
      entry_template={
        "debit_element_id": "elem_rent",
        "credit_element_id": "elem_prepaid",
        "memo_template": "Prepaid rent",
      },
      schedule_metadata={"original_amount": 225000},
    )
    body = mock_op.call_args.kwargs["body"].to_dict()
    assert body["structure_id"] == "str_sched_1"
    assert body["period_end"] == "2027-06-30"
    assert body["monthly_amount"] == 12500
    assert body["entry_template"]["memo_template"] == "Prepaid rent"
    assert body["schedule_metadata"]["original_amount"] == 225000
    assert "period_start" not in body
    assert "method" not in body["schedule_metadata"]


@pytest.mark.unit
class TestPeriodCloseAdditionalOps:
  @patch("robosystems_client.clients.ledger_client.op_set_close_target")
  def test_set_close_target(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "set-close-target",
      {"period": "2026-03", "close_target": "2026-03"},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.set_close_target(graph_id, "2026-03", note="End of Q1")
    assert result["period"] == "2026-03"
    body = mock_op.call_args.kwargs["body"]
    assert body.period == "2026-03"
    assert body.note == "End of Q1"

  @patch("robosystems_client.clients.ledger_client.op_reopen_period")
  def test_reopen_period(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "reopen-period",
      {"period": "2026-02", "status": "open", "entries_unposted": 3},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.reopen_period(
      graph_id, "2026-02", reason="Correction required", note="Found error in entry"
    )
    assert result["entries_unposted"] == 3
    body = mock_op.call_args.kwargs["body"]
    assert body.period == "2026-02"
    assert body.reason == "Correction required"
    assert body.note == "Found error in entry"

  @patch("robosystems_client.clients.ledger_client.op_create_event_block")
  def test_create_journal_entry_with_adjusting_type(
    self, mock_op, mock_config, graph_id
  ):
    """create_manual_closing_entry was retired — create_journal_entry covers
    the same shape (free-form line items + entry type) via the event-block
    surface.
    """
    envelope = _envelope(
      "create-event-block",
      {"id": "evt_manual_1", "event_type": "journal_entry_recorded"},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.create_journal_entry(
      graph_id,
      posting_date="2026-03-31",
      memo="Manual accrual",
      line_items=[
        {"element_id": "elem_exp", "debit_amount": 25000, "credit_amount": 0},
        {"element_id": "elem_accrued", "debit_amount": 0, "credit_amount": 25000},
      ],
      type="adjusting",
    )
    assert result["event_type"] == "journal_entry_recorded"
    body = mock_op.call_args.kwargs["body"]
    metadata = body.metadata.to_dict()
    assert metadata["memo"] == "Manual accrual"
    assert len(metadata["line_items"]) == 2
    assert metadata["line_items"][0]["element_id"] == "elem_exp"
    assert metadata["line_items"][0]["debit_amount"] == 25000
    assert metadata["type"] == "adjusting"


# ── Variable-stripping behaviour in _query ────────────────────────────


@pytest.mark.unit
class TestLedgerQueryNoneStripping:
  """``_query`` drops ``None`` variables before sending to GraphQL.

  Rationale lives in ``strip_none_vars`` — some Strawberry resolvers
  treat ``isActive: null`` as "filter for inactive" rather than "not
  provided". The facade takes ``None`` to mean "not provided".
  """

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_accounts_strips_none_filters(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "accounts": {
        "accounts": [],
        "pagination": {"total": 0, "limit": 25, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    client.list_accounts(graph_id, classification=None, is_active=None, limit=25)
    # Only the non-None variables are forwarded
    variables = mock_execute.call_args[0][2]
    assert variables == {"limit": 25, "offset": 0}
    assert "classification" not in variables
    assert "isActive" not in variables

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_accounts_keeps_explicitly_set_filters(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {
      "accounts": {
        "accounts": [],
        "pagination": {"total": 0, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    client.list_accounts(graph_id, classification="asset", is_active=True)
    variables = mock_execute.call_args[0][2]
    assert variables["classification"] == "asset"
    assert variables["isActive"] is True
    # And False (falsy but not None) is also kept
    client.list_accounts(graph_id, is_active=False)
    variables = mock_execute.call_args[0][2]
    assert variables["isActive"] is False


# ── Event blocks (preview + status transitions) ──────────────────────────


@pytest.mark.unit
class TestEventBlockOps:
  _PREVIEW_BODY = {
    "event_type": "journal_entry_recorded",
    "event_category": "adjustment",
    "source": "native",
    "occurred_at": "2026-03-31T00:00:00+00:00",
    "apply_handlers": True,
    "metadata": {
      "posting_date": "2026-03-31",
      "memo": "preview",
      "line_items": [
        {"element_id": "elem_a", "debit_amount": 100, "credit_amount": 0},
        {"element_id": "elem_b", "debit_amount": 0, "credit_amount": 100},
      ],
      "type": "standard",
      "status": "draft",
    },
  }

  @patch("robosystems_client.clients.ledger_client.op_preview_event_block")
  def test_preview_event_block_returns_planned_rows(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "preview-event-block",
      {"would_succeed": True, "planned_transactions": [], "validation_errors": []},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.preview_event_block(graph_id, self._PREVIEW_BODY)
    assert result["would_succeed"] is True
    body = mock_op.call_args.kwargs["body"]
    assert body.event_type == "journal_entry_recorded"

  @patch("robosystems_client.clients.ledger_client.op_preview_event_block")
  def test_preview_event_block_surfaces_validation_errors(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "preview-event-block",
      {"would_succeed": False, "validation_errors": ["Line items unbalanced"]},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.preview_event_block(graph_id, self._PREVIEW_BODY)
    assert result["would_succeed"] is False
    assert "unbalanced" in result["validation_errors"][0]

  @patch("robosystems_client.clients.ledger_client.op_update_event_block")
  def test_update_event_block_status_transition(self, mock_op, mock_config, graph_id):
    envelope = _envelope("update-event-block", {"id": "evt_1", "status": "committed"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.update_event_block(
      graph_id, {"event_id": "evt_1", "transition_to": "committed"}
    )
    assert result["status"] == "committed"
    body = mock_op.call_args.kwargs["body"]
    assert body.event_id == "evt_1"
    assert body.transition_to.value == "committed"

  @patch("robosystems_client.clients.ledger_client.op_update_event_block")
  def test_update_event_block_supersede_with_successor(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("update-event-block", {})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.update_event_block(
      graph_id,
      {
        "event_id": "evt_1",
        "transition_to": "superseded",
        "superseded_by_id": "evt_2",
      },
    )
    body = mock_op.call_args.kwargs["body"]
    assert body.superseded_by_id == "evt_2"

  @patch("robosystems_client.clients.ledger_client.op_update_event_block")
  def test_update_event_block_metadata_patch(self, mock_op, mock_config, graph_id):
    envelope = _envelope("update-event-block", {})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.update_event_block(
      graph_id,
      {
        "event_id": "evt_1",
        "description": "Updated description",
        "metadata_patch": {"reason": "duplicate"},
      },
    )
    body = mock_op.call_args.kwargs["body"]
    assert body.description == "Updated description"
    assert body.metadata_patch.to_dict() == {"reason": "duplicate"}


# ── Management dimensions ─────────────────────────────────────────────────


@pytest.mark.unit
class TestDimensions:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_trial_balance_slices_by_one_member(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {
      "trialBalance": {
        "totalDebits": 0,
        "totalCredits": 500,
        "sliced": True,
        "rows": [],
      }
    }
    client = LedgerClient(mock_config)
    tb = client.get_trial_balance(
      graph_id, dimension_type="department", dimension_member_id="dim_sales"
    )
    variables = mock_execute.call_args[0][2]
    assert variables["dimensionType"] == "department"
    assert variables["dimensionMemberId"] == "dim_sales"
    assert tb is not None and tb.sliced is True

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_dimensions_lists_members_and_axes(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {
      "dimensions": {
        "types": ["department"],
        "dimensions": [
          {
            "id": "dim_sales",
            "dimensionType": "department",
            "name": "Sales",
            "value": "sales",
            "source": "native",
            "isActive": True,
            "lineCount": 3,
            "createdAt": None,
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    found = client.get_dimensions(graph_id, dimension_type="department")
    assert mock_execute.call_args[0][2] == {
      "dimensionType": "department",
      "includeInactive": False,
    }
    assert found is not None
    assert found.types == ["department"]
    assert found.dimensions[0].line_count == 3

  @patch("robosystems_client.clients.ledger_client.op_create_dimension")
  def test_create_dimension(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope("create-dimension", {"id": "dim_1", "name": "Sales"})
    )
    client = LedgerClient(mock_config)
    result = client.create_dimension(
      graph_id, {"dimension_type": "department", "name": "Sales"}
    )
    assert result["id"] == "dim_1"
    body = mock_op.call_args.kwargs["body"]
    assert (body.dimension_type, body.name) == ("department", "Sales")

  @patch("robosystems_client.clients.ledger_client.op_update_dimension")
  def test_update_dimension_retires(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope("update-dimension", {"id": "dim_1", "is_active": False})
    )
    client = LedgerClient(mock_config)
    result = client.update_dimension(
      graph_id, {"dimension_id": "dim_1", "is_active": False}
    )
    assert result["is_active"] is False
    assert mock_op.call_args.kwargs["body"].is_active is False


# ── Agents ────────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestAgentOps:
  @patch("robosystems_client.clients.ledger_client.op_create_agent")
  def test_create_agent_basic(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "create-agent", {"id": "agt_1", "agent_type": "customer", "name": "ACME"}
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.create_agent(graph_id, {"agent_type": "customer", "name": "ACME"})
    assert result["id"] == "agt_1"
    call_kwargs = mock_op.call_args.kwargs
    assert call_kwargs["graph_id"] == graph_id
    assert call_kwargs["idempotency_key"] is UNSET
    body = call_kwargs["body"]
    assert str(body.agent_type) == "customer"
    assert body.name == "ACME"

  @patch("robosystems_client.clients.ledger_client.op_create_agent")
  def test_create_agent_with_optional_fields(self, mock_op, mock_config, graph_id):
    envelope = _envelope("create-agent", {"id": "agt_1"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.create_agent(
      graph_id,
      {
        "agent_type": "vendor",
        "name": "Office Supplier",
        "legal_name": "Office Supplier Inc.",
        "tax_id": "12-3456789",
        "email": "ap@supplier.com",
        "is_1099_recipient": True,
        "source": "quickbooks",
        "external_id": "qb_vendor_42",
      },
    )
    body = mock_op.call_args.kwargs["body"]
    assert body.tax_id == "12-3456789"
    assert body.is_1099_recipient is True
    assert body.external_id == "qb_vendor_42"

  @patch("robosystems_client.clients.ledger_client.op_create_agent")
  def test_create_agent_forwards_idempotency_key(self, mock_op, mock_config, graph_id):
    envelope = _envelope("create-agent", {})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.create_agent(
      graph_id,
      {"agent_type": "customer", "name": "X"},
      idempotency_key="idem-agent-1",
    )
    assert mock_op.call_args.kwargs["idempotency_key"] == "idem-agent-1"

  @patch("robosystems_client.clients.ledger_client.op_update_agent")
  def test_update_agent_basic(self, mock_op, mock_config, graph_id):
    envelope = _envelope("update-agent", {"id": "agt_1", "name": "New Name"})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.update_agent(graph_id, {"agent_id": "agt_1", "name": "New Name"})
    assert result["name"] == "New Name"
    body = mock_op.call_args.kwargs["body"]
    assert body.agent_id == "agt_1"
    assert body.name == "New Name"

  @patch("robosystems_client.clients.ledger_client.op_update_agent")
  def test_update_agent_metadata_patch(self, mock_op, mock_config, graph_id):
    envelope = _envelope("update-agent", {})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.update_agent(
      graph_id,
      {"agent_id": "agt_1", "metadata_patch": {"region": "us-west"}},
    )
    body = mock_op.call_args.kwargs["body"]
    assert body.metadata_patch.to_dict() == {"region": "us-west"}

  @patch("robosystems_client.clients.ledger_client.op_update_agent")
  def test_update_agent_sets_a_default_account(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(_envelope("update-agent", {}))
    client = LedgerClient(mock_config)
    client.update_agent(
      graph_id,
      {
        "agent_id": "agt_1",
        "classification_element_id": "elem_payroll",
        "classification_mode": "suggest",
      },
    )
    sent = mock_op.call_args.kwargs["body"].to_dict()
    assert sent["classification_element_id"] == "elem_payroll"
    assert sent["classification_mode"] == "suggest"

  @patch("robosystems_client.clients.ledger_client.op_learn_classification_defaults")
  def test_learn_classification_defaults(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope(
        "learn-classification-defaults",
        {
          "agents_learned": 12,
          "agents_kept": 0,
          "lines_read": 61,
          "open_lines_resuggested": 9,
          "dry_run": True,
        },
      )
    )
    client = LedgerClient(mock_config)
    result = client.learn_classification_defaults(graph_id, dry_run=True)
    assert result["agents_learned"] == 12
    assert mock_op.call_args.kwargs["body"].to_dict() == {"dry_run": True}

  @patch("robosystems_client.clients.ledger_client.op_accept_suggestions")
  def test_accept_suggestions(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope(
        "accept-suggestions",
        {
          "selected": 3,
          "classified": 0,
          "committed": 2,
          "skipped": 1,
          "truncated": False,
          "dry_run": False,
          "lines": [
            {
              "event_id": "evt_1",
              "outcome": "committed",
              "reason": None,
              "detail": None,
              "element_id": "elem_software",
              "description": "GUSTO 10-01",
            },
            {
              "event_id": "evt_2",
              "outcome": "skipped",
              "reason": "closed_period",
              "detail": "Period 2026-08 is closed.",
              "element_id": "elem_software",
              "description": "GUSTO 08-12",
            },
          ],
        },
      )
    )
    client = LedgerClient(mock_config)
    result = client.accept_suggestions(
      graph_id,
      {"entity_id": "ent_sub", "suggestion_source": "agent_default", "commit": True},
    )
    assert result["committed"] == 2
    assert result["lines"][1]["reason"] == "closed_period"
    sent = mock_op.call_args.kwargs["body"].to_dict()
    assert sent["entity_id"] == "ent_sub"
    assert sent["suggestion_source"] == "agent_default"
    assert sent["commit"] is True

  @patch("robosystems_client.clients.ledger_client.op_accept_suggestions")
  def test_accept_suggestions_refuses_a_misspelled_field(
    self, mock_op, mock_config, graph_id
  ):
    """A misspelled ``dry_run`` must not become a real run."""
    client = LedgerClient(mock_config)
    with pytest.raises(ValueError, match="dryrun"):
      client.accept_suggestions(graph_id, {"dryrun": True, "commit": True})
    mock_op.assert_not_called()

  @patch("robosystems_client.clients.ledger_client.op_accept_suggestions")
  def test_accept_suggestions_with_nothing_named(self, mock_op, mock_config, graph_id):
    """No filters: every open suggested line of the group parent, classified
    only — the server's own defaults."""
    mock_op.return_value = _mock_response(
      _envelope(
        "accept-suggestions",
        {
          "selected": 0,
          "classified": 0,
          "committed": 0,
          "skipped": 0,
          "truncated": False,
          "dry_run": False,
          "lines": [],
        },
      )
    )
    client = LedgerClient(mock_config)
    client.accept_suggestions(graph_id)
    # An empty body: every default is the server's.
    assert mock_op.call_args.kwargs["body"].to_dict() == {}


# ── Event handlers ────────────────────────────────────────────────────────


@pytest.mark.unit
class TestEventHandlerOps:
  _HANDLER_BODY = {
    "name": "Stripe charge -> revenue",
    "event_type": "invoice_paid",
    "event_category": "sales",
    "match_source": "stripe",
    "transaction_template": {
      "transactions": [
        {
          "entry_template": {
            "debit": {"element_id": "elem_cash", "amount": "{{ event.amount }}"},
            "credit": {
              "element_id": "elem_revenue",
              "amount": "{{ event.amount }}",
            },
          }
        }
      ]
    },
    "priority": 100,
  }

  @patch("robosystems_client.clients.ledger_client.op_create_event_handler")
  def test_create_event_handler_returns_handler(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "create-event-handler",
      {"id": "eh_1", "name": self._HANDLER_BODY["name"]},
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.create_event_handler(graph_id, self._HANDLER_BODY)
    assert result["id"] == "eh_1"
    body = mock_op.call_args.kwargs["body"]
    assert body.event_type == "invoice_paid"
    assert body.match_source == "stripe"
    assert body.priority == 100

  @patch("robosystems_client.clients.ledger_client.op_update_event_handler")
  def test_update_event_handler_basic(self, mock_op, mock_config, graph_id):
    envelope = _envelope("update-event-handler", {"id": "eh_1", "is_active": False})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.update_event_handler(
      graph_id, {"event_handler_id": "eh_1", "is_active": False}
    )
    assert result["is_active"] is False
    body = mock_op.call_args.kwargs["body"]
    assert body.event_handler_id == "eh_1"
    assert body.is_active is False

  @patch("robosystems_client.clients.ledger_client.op_update_event_handler")
  def test_update_event_handler_approve_flag(self, mock_op, mock_config, graph_id):
    envelope = _envelope("update-event-handler", {})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.update_event_handler(graph_id, {"event_handler_id": "eh_1", "approve": True})
    body = mock_op.call_args.kwargs["body"]
    assert body.approve is True


# ── Financial statements ──────────────────────────────────────────────────


@pytest.mark.unit
class TestFinancialStatementOps:
  @patch("robosystems_client.clients.ledger_client.op_live_financial_statement")
  def test_live_financial_statement_with_period_window(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "live-financial-statement",
      {
        "statement_type": "income_statement",
        "rows": [{"element": "us-gaap:Revenues", "value": 1000000}],
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.live_financial_statement(
      graph_id,
      {
        "statement_type": "income_statement",
        "period_start": "2026-01-01",
        "period_end": "2026-03-31",
      },
    )
    assert result["statement_type"] == "income_statement"
    body = mock_op.call_args.kwargs["body"]
    assert str(body.statement_type) == "income_statement"

  @patch("robosystems_client.clients.ledger_client.op_consolidation_worksheet")
  def test_consolidation_worksheet(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "consolidation-worksheet",
      {
        "graph_id": graph_id,
        "entity_id": "entity_parent",
        "statement_type": "balance_sheet",
        "period": {"start": "2026-08-01", "end": "2026-08-31", "label": "Current"},
        "columns": [
          {
            "key": "consolidated",
            "label": "Consolidated",
            "kind": "consolidated",
            "in_sum": True,
          }
        ],
        "rows": [],
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.consolidation_worksheet(
      graph_id,
      {
        "statement_type": "balance_sheet",
        "period_start": "2026-08-01",
        "period_end": "2026-08-31",
      },
    )
    assert result["columns"][0]["kind"] == "consolidated"
    body = mock_op.call_args.kwargs["body"]
    assert str(body.statement_type) == "balance_sheet"

  @patch("robosystems_client.clients.ledger_client.op_preview_consolidation_entries")
  def test_preview_consolidation_entries(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "preview-consolidation-entries",
      {
        "period": "2026-08",
        "period_start": "2026-08-01",
        "period_end": "2026-08-31",
        "consolidation_entity_id": "ent_adj",
        "proposals": [],
        "up_to_date": True,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.preview_consolidation_entries(graph_id, "2026-08")
    assert result["up_to_date"] is True
    assert mock_op.call_args.kwargs["body"].to_dict() == {"period": "2026-08"}

  @patch("robosystems_client.clients.ledger_client.op_live_financial_statement")
  def test_live_financial_statement_with_fiscal_year(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("live-financial-statement", {})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.live_financial_statement(
      graph_id,
      {"statement_type": "balance_sheet", "fiscal_year": 2026, "limit": 50},
    )
    body = mock_op.call_args.kwargs["body"]
    assert body.fiscal_year == 2026
    assert body.limit == 50

  @patch("robosystems_client.clients.ledger_client.op_financial_statement_analysis")
  def test_financial_statement_analysis_with_report_id(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "financial-statement-analysis",
      {
        "statement_type": "income_statement",
        "analysis": {"gross_margin": 0.42},
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.financial_statement_analysis(
      graph_id,
      {"statement_type": "income_statement", "report_id": "rep_1"},
    )
    assert result["analysis"]["gross_margin"] == 0.42
    body = mock_op.call_args.kwargs["body"]
    assert body.report_id == "rep_1"

  @patch("robosystems_client.clients.ledger_client.op_financial_statement_analysis")
  def test_financial_statement_analysis_with_ticker(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("financial-statement-analysis", {})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.financial_statement_analysis(
      "sec",
      {
        "statement_type": "balance_sheet",
        "ticker": "NVDA",
        "fiscal_year": 2025,
      },
    )
    body = mock_op.call_args.kwargs["body"]
    assert body.ticker == "NVDA"
    assert body.fiscal_year == 2025


# ── Bundle download (GraphQL reportDownloadUrl → follow presigned URL) ──


@pytest.mark.unit
class TestDownloadReportBundle:
  """``download_report_bundle`` resolves a presigned URL via GraphQL
  (``reportDownloadUrl``), then follows it with httpx to pull the
  bytes — these tests stub ``_query`` and the httpx Client."""

  def _gql_data(self, content_type: str, fmt: str, gen: int = 1) -> dict:
    """Raw GraphQL `data` for the reportDownloadUrl field (camelCase)."""
    return {
      "reportDownloadUrl": {
        "downloadUrl": "https://s3.example.com/bundles/rpt_01/g1",
        "expiresAt": "2026-05-28T12:30:00Z",
        "contentType": content_type,
        "format": fmt,
        "generationCount": gen,
      }
    }

  def _mock_artifact(self, content: bytes, filename: str) -> Mock:
    resp = Mock()
    resp.status_code = 200
    resp.headers = {"content-disposition": f'attachment; filename="{filename}"'}
    resp.content = content
    return resp

  def _patch_httpx(self, mock_client_cls, artifact: Mock) -> Mock:
    mock_client = Mock()
    mock_client.__enter__ = Mock(return_value=mock_client)
    mock_client.__exit__ = Mock(return_value=None)
    mock_client.get.return_value = artifact
    mock_client_cls.return_value = mock_client
    return mock_client

  @patch("robosystems_client.clients.ledger_client.httpx.Client")
  def test_default_download_is_the_holon(self, mock_client_cls, mock_config, graph_id):
    """No format: the holon. GraphQL resolves the URL, client follows it."""
    mock_client = self._patch_httpx(
      mock_client_cls,
      self._mock_artifact(b'{"@graph": []}', "rpt_01-g2.holon.jsonld"),
    )
    with patch.object(
      LedgerClient,
      "_query",
      return_value=self._gql_data("application/ld+json", "holon-jsonld", gen=2),
    ) as mock_query:
      result = LedgerClient(mock_config).download_report_bundle(graph_id, "rpt_01")

    assert result.content == b'{"@graph": []}'
    assert result.filename == "rpt_01-g2.holon.jsonld"
    assert result.format == "holon-jsonld"
    assert result.content_type == "application/ld+json"
    assert result.generation_count == 2
    # GraphQL var carries the enum NAME, not the wire flavor string.
    assert mock_query.call_args.args[2]["format"] == "HOLON_JSONLD"
    # The bytes come from following the presigned URL.
    assert mock_client.get.call_args.args[0].startswith("https://s3.example.com/")

  @patch("robosystems_client.clients.ledger_client.httpx.Client")
  def test_lineage_download_takes_the_short_alias(
    self, mock_client_cls, mock_config, graph_id
  ):
    """``holon-jsonld-lineage`` names the lineage holon; with no filename from
    the server it lands as ``.lineage.holon.jsonld``, never ``.tavi.json``."""
    artifact = self._mock_artifact(b'{"@graph": []}', "")
    artifact.headers = {}
    self._patch_httpx(mock_client_cls, artifact)
    with patch.object(
      LedgerClient,
      "_query",
      return_value=self._gql_data("application/ld+json", "holon-jsonld-lineage", gen=3),
    ) as mock_query:
      result = LedgerClient(mock_config).download_report_bundle(
        graph_id, "rpt_01", format="holon-jsonld-lineage"
      )

    assert mock_query.call_args.args[2]["format"] == "HOLON_JSONLD_LINEAGE"
    assert result.format == "holon-jsonld-lineage"
    assert result.filename == "rpt_01-g3.lineage.holon.jsonld"

  @patch("robosystems_client.clients.ledger_client.httpx.Client")
  def test_databook_download_takes_the_short_alias(
    self, mock_client_cls, mock_config, graph_id, tmp_path
  ):
    """``databook`` names the DataBook; it is Markdown, written to disk as the
    bytes that arrived, and with no filename from the server it lands as
    ``.databook.md``, never ``.tavi.json``."""
    body = "---\nid: x\n---\n\n# Acme — 10-K\n".encode()
    artifact = self._mock_artifact(body, "")
    artifact.headers = {}
    self._patch_httpx(mock_client_cls, artifact)
    with patch.object(
      LedgerClient,
      "_query",
      return_value=self._gql_data("text/markdown; charset=utf-8", "databook", gen=3),
    ) as mock_query:
      result = LedgerClient(mock_config).download_report_bundle(
        graph_id, "rpt_01", format="databook", to=tmp_path / "report.databook.md"
      )

    assert mock_query.call_args.args[2]["format"] == "DATABOOK"
    assert result.format == "databook"
    assert result.content_type == "text/markdown; charset=utf-8"
    assert result.filename == "rpt_01-g3.databook.md"
    assert (tmp_path / "report.databook.md").read_bytes() == body

  @patch("robosystems_client.clients.ledger_client.httpx.Client")
  def test_workbook_download_takes_the_short_alias(
    self, mock_client_cls, mock_config, graph_id, tmp_path
  ):
    """``workbook`` names the Excel file; it is written to disk as the bytes
    that arrived, and with no filename from the server it lands as ``.xlsx``."""
    xlsx = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    body = b"PK\x03\x04 the workbook"
    artifact = self._mock_artifact(body, "")
    artifact.headers = {}
    self._patch_httpx(mock_client_cls, artifact)
    with patch.object(
      LedgerClient, "_query", return_value=self._gql_data(xlsx, "workbook", gen=3)
    ) as mock_query:
      result = LedgerClient(mock_config).download_report_bundle(
        graph_id, "rpt_01", format="workbook", to=tmp_path / "report.xlsx"
      )

    assert mock_query.call_args.args[2]["format"] == "WORKBOOK"
    assert result.format == "workbook"
    assert result.content_type == xlsx
    assert result.filename == "rpt_01-g3.xlsx"
    assert (tmp_path / "report.xlsx").read_bytes() == body

  @patch("robosystems_client.clients.ledger_client.httpx.Client")
  def test_xbrl_download_follows_presigned_url(
    self, mock_client_cls, mock_config, graph_id
  ):
    """XBRL: same presigned-URL path now (no more direct zip stream)."""
    zip_bytes = b"PK\x03\x04dummy-zip-payload"
    self._patch_httpx(mock_client_cls, self._mock_artifact(zip_bytes, "rpt_01-g3.zip"))
    with patch.object(
      LedgerClient,
      "_query",
      return_value=self._gql_data("application/zip", "xbrl-2.1", gen=3),
    ) as mock_query:
      result = LedgerClient(mock_config).download_report_bundle(
        graph_id, "rpt_01", format="xbrl-2.1"
      )

    assert result.content == zip_bytes
    assert result.filename == "rpt_01-g3.zip"
    assert result.format == "xbrl-2.1"
    assert result.content_type == "application/zip"
    assert result.generation_count == 3
    assert mock_query.call_args.args[2]["format"] == "XBRL_2_1"

  @patch("robosystems_client.clients.ledger_client.httpx.Client")
  def test_tavi_download_maps_the_alias_and_names_the_file(
    self, mock_client_cls, mock_config, graph_id
  ):
    """Tavi: ``"tavi"`` maps to ``TAVI``; without a content-disposition the
    filename falls back to ``{report}-g{n}.tavi.json``."""
    artifact = self._mock_artifact(b'{"documentInfo":{}}', "unused")
    artifact.headers = {}
    self._patch_httpx(mock_client_cls, artifact)
    with patch.object(
      LedgerClient,
      "_query",
      return_value=self._gql_data("application/json", "tavi", gen=4),
    ) as mock_query:
      result = LedgerClient(mock_config).download_report_bundle(
        graph_id, "rpt_01", format="tavi"
      )

    assert result.filename == "rpt_01-g4.tavi.json"
    assert result.format == "tavi"
    assert result.content_type == "application/json"
    assert mock_query.call_args.args[2]["format"] == "TAVI"

  @patch("robosystems_client.clients.ledger_client.httpx.Client")
  def test_to_arg_writes_bytes_to_disk(
    self, mock_client_cls, mock_config, graph_id, tmp_path
  ):
    """``to=path`` writes the artifact and exposes ``result.path``."""
    zip_bytes = b"PK\x03\x04zip"
    self._patch_httpx(mock_client_cls, self._mock_artifact(zip_bytes, "rpt_01-g1.zip"))
    target = tmp_path / "subdir" / "out.zip"
    with patch.object(
      LedgerClient,
      "_query",
      return_value=self._gql_data("application/zip", "xbrl-2.1"),
    ):
      result = LedgerClient(mock_config).download_report_bundle(
        graph_id, "rpt_01", format="xbrl-2.1", to=str(target)
      )

    assert result.path == target
    assert target.read_bytes() == zip_bytes
    # Parent directories get created automatically.
    assert target.parent.is_dir()

  @patch("robosystems_client.clients.ledger_client.httpx.Client")
  def test_presigned_url_non_200_raises(self, mock_client_cls, mock_config, graph_id):
    err_resp = Mock(status_code=403, text="expired")
    err_resp.headers = {}
    self._patch_httpx(mock_client_cls, err_resp)
    with patch.object(
      LedgerClient,
      "_query",
      return_value=self._gql_data("application/json", "tavi"),
    ):
      with pytest.raises(RuntimeError, match="Failed to follow presigned URL"):
        LedgerClient(mock_config).download_report_bundle(graph_id, "rpt_01")

  @patch("robosystems_client.clients.ledger_client.httpx.Client")
  def test_missing_report_raises(self, mock_client_cls, mock_config, graph_id):
    with patch.object(LedgerClient, "_query", return_value={"reportDownloadUrl": None}):
      with pytest.raises(RuntimeError, match="not found"):
        LedgerClient(mock_config).download_report_bundle(graph_id, "rpt_missing")
    # Never reaches the artifact fetch.
    mock_client_cls.assert_not_called()

  def test_no_token_raises(self, mock_config, graph_id):
    mock_config["token"] = None
    with pytest.raises(RuntimeError, match="No API key"):
      LedgerClient(mock_config).download_report_bundle(graph_id, "rpt_01")


def test_parse_filename_quoted():
  from robosystems_client.clients.ledger_client import _parse_filename

  assert _parse_filename('attachment; filename="rpt_01-g1.jsonld"') == (
    "rpt_01-g1.jsonld"
  )


def test_parse_filename_unquoted():
  from robosystems_client.clients.ledger_client import _parse_filename

  assert _parse_filename("attachment; filename=rpt_01-g1.zip") == "rpt_01-g1.zip"


def test_parse_filename_missing_returns_none():
  from robosystems_client.clients.ledger_client import _parse_filename

  assert _parse_filename("") is None
  assert _parse_filename("attachment") is None


# ── Mapping candidates ─────────────────────────────────────────────────


@pytest.mark.unit
class TestMappingCandidates:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_mapping_candidates(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "mappingCandidates": [
        {
          "id": "el_1",
          "name": "Cash",
          "qname": "rs-gaap:Cash",
          "trait": "asset",
        }
      ]
    }
    client = LedgerClient(mock_config)
    candidates = client.get_mapping_candidates(graph_id, "asset")
    assert len(candidates) == 1
    assert candidates[0].qname == "rs-gaap:Cash"
    assert mock_execute.call_args[0][0] == graph_id
    variables = mock_execute.call_args[0][2]
    assert variables == {"classification": "asset"}


# ── Information block read options ─────────────────────────────────────


@pytest.mark.unit
class TestInformationBlockReadOptions:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_information_block_strips_unset_options(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"informationBlock": None}
    client = LedgerClient(mock_config)
    assert client.get_information_block(graph_id, "blk_1") is None
    # Only `id` goes over the wire — unset options are stripped, so the
    # document's defaults apply (series=false, no scenario, no window).
    variables = mock_execute.call_args[0][2]
    assert variables == {"id": "blk_1"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_information_block_forwards_scenario_series_window(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"informationBlock": None}
    client = LedgerClient(mock_config)
    client.get_information_block(
      graph_id,
      "blk_1",
      scenario_id="struct_fc",
      series=True,
      series_history=6,
      series_forecast=12,
    )
    variables = mock_execute.call_args[0][2]
    assert variables == {
      "id": "blk_1",
      "scenarioId": "struct_fc",
      "series": True,
      "seriesHistory": 6,
      "seriesForecast": 12,
    }

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_block_reads_forward_the_entity(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {"informationBlock": None}
    client = LedgerClient(mock_config)
    client.get_information_block(graph_id, "blk_1", entity_id="ent_sub")
    assert mock_execute.call_args[0][2] == {"id": "blk_1", "entityId": "ent_sub"}

    mock_execute.return_value = {"informationBlocks": []}
    client.list_information_blocks(graph_id, block_type="forecast", entity_id="ent_sub")
    assert mock_execute.call_args[0][2] == {
      "blockType": "forecast",
      "entityId": "ent_sub",
    }

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_mapping_candidates_forward_the_entity(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"mappingCandidates": []}
    client = LedgerClient(mock_config)
    client.get_mapping_candidates(graph_id, "asset", entity_id="ent_sub")
    assert mock_execute.call_args[0][2] == {
      "classification": "asset",
      "entityId": "ent_sub",
    }


@pytest.mark.unit
class TestFlowCandidates:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_flow_candidates(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "flowCandidates": [
        {
          "elementId": "el_capex",
          "qname": "rs-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
          "name": "Payments to Acquire Property, Plant, and Equipment",
          "activity": "investing",
        },
        {
          "elementId": "el_std",
          "qname": "rs-gaap:ProceedsFromShortTermDebt",
          "name": "Proceeds from Short-Term Debt",
          "activity": "financing",
        },
      ]
    }
    client = LedgerClient(mock_config)
    rows = client.get_flow_candidates(graph_id)
    assert [r.qname for r in rows] == [
      "rs-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
      "rs-gaap:ProceedsFromShortTermDebt",
    ]
    assert rows[1].activity == "financing"
    assert mock_execute.call_args[0][0] == graph_id
    # No entity named: the read defaults to the group parent.
    assert mock_execute.call_args[0][2] in (None, {})

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_flow_candidates_forward_the_entity(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"flowCandidates": []}
    client = LedgerClient(mock_config)
    client.get_flow_candidates(graph_id, entity_id="ent_sub")
    assert mock_execute.call_args[0][2] == {"entityId": "ent_sub"}


@pytest.mark.unit
class TestClassificationStats:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_classification_stats(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "classificationStats": {
        "period": "2026-10",
        "entityId": "ent_sub",
        "lines": 5,
        "accepted": 2,
        "overridden": 1,
        "unsuggested": 1,
        "split": 1,
        "unstamped": 1,
        "humanChoiceShare": 0.6,
        "openLines": 2,
        "bySource": [
          {
            "source": "agent_default",
            "lines": 3,
            "accepted": 2,
            "overridden": 1,
            "unsuggested": 0,
            "split": 0,
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    stats = client.get_classification_stats(graph_id, "2026-10", entity_id="ent_sub")
    assert stats is not None
    assert (stats.lines, stats.accepted, stats.human_choice_share) == (5, 2, 0.6)
    assert stats.by_source[0].source == "agent_default"
    assert mock_execute.call_args[0][2] == {"period": "2026-10", "entityId": "ent_sub"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_classification_stats_default_to_the_parent_and_may_be_null(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"classificationStats": None}
    client = LedgerClient(mock_config)
    assert client.get_classification_stats(graph_id, "2026-10") is None
    assert mock_execute.call_args[0][2] == {"period": "2026-10"}


_BUCKETS = {
  "currentCents": 0,
  "oneToThirtyCents": 0,
  "thirtyOneToSixtyCents": 10000,
  "sixtyOneToNinetyCents": 0,
  "overNinetyCents": 0,
  "unappliedCreditCents": 0,
  "totalCents": 10000,
}

_OPEN_ITEM = {
  "eventId": "evt_1",
  "entityId": "ent_parent",
  "agentId": "agt_acme",
  "occurredOn": "2026-08-15",
  "documentNumber": "1042",
  "description": None,
  "originalCents": 10000,
  "settledCents": 0,
  "openCents": 10000,
  "currency": "USD",
  "dueDate": "2026-08-15",
  "dueDateBasis": "defaulted",
  "daysPastDue": 46,
  "bucket": "thirty_one_to_sixty",
}


def _aged(kind: str) -> dict:
  return {
    "kind": kind,
    "asOf": "2026-09-30",
    "scope": "group",
    "entityId": "ent_parent",
    "memberEntityIds": ["ent_parent", "ent_sub"],
    "buckets": _BUCKETS,
    "agents": [
      {
        "agentId": "agt_acme",
        "agentName": "Acme",
        "openItemCount": 1,
        "oldestDueDate": "2026-08-15",
        "buckets": _BUCKETS,
      }
    ],
    "defaultedDueDateCount": 1,
    "intercompany": [],
    "pairs": [],
    "tieOuts": [
      {
        "entityId": "ent_parent",
        "accounts": [{"elementId": "el_ar", "code": "1100", "name": "A/R"}],
        "controlBalanceCents": 10000,
        "openItemsCents": 10000,
        "pendingCloseCents": 2500,
        "differenceCents": 0,
      }
    ],
  }


@pytest.mark.unit
class TestReceivablesAndPayables:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_aged_receivables_at_a_date_for_the_group(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"agedReceivables": _aged("receivables")}
    client = LedgerClient(mock_config)
    aged = client.get_aged_balances(
      graph_id, "receivables", as_of="2026-09-30", scope="group"
    )
    assert aged.buckets.thirty_one_to_sixty_cents == 10000
    assert aged.agents[0].agent_name == "Acme"
    assert aged.tie_outs[0].difference_cents == 0
    assert aged.tie_outs[0].pending_close_cents == 2500
    assert "pendingCloseCents" in mock_execute.call_args[0][1]
    assert "agedReceivables" in mock_execute.call_args[0][1]
    assert mock_execute.call_args[0][2] == {"asOf": "2026-09-30", "scope": "group"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_aged_payables_read_their_own_field(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"agedPayables": _aged("payables")}
    client = LedgerClient(mock_config)
    assert client.get_aged_balances(graph_id, "payables").kind == "payables"
    assert "agedPayables" in mock_execute.call_args[0][1]
    assert mock_execute.call_args[0][2] == {"scope": "entity"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_one_counterpartys_open_items(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {"openItemsForAgent": [_OPEN_ITEM]}
    client = LedgerClient(mock_config)
    [item] = client.get_open_items_for_agent(graph_id, "agt_acme", "receivables")
    assert (item.open_cents, item.due_date_basis) == (10000, "defaulted")
    assert mock_execute.call_args[0][2] == {
      "agentId": "agt_acme",
      "kind": "receivables",
    }

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_discharge_candidates_or_none(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "dischargeCandidates": {
        "eventId": "evt_line",
        "kind": "receivables",
        "amountCents": 10000,
        "classifiedToControl": True,
        "candidates": [
          {
            **_OPEN_ITEM,
            "accounts": [
              {"elementId": "el_ap", "code": "2000", "name": "Accounts Payable"}
            ],
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    candidates = client.get_discharge_candidates(graph_id, "evt_line")
    assert candidates is not None
    assert candidates.classified_to_control
    assert candidates.candidates[0].event_id == "evt_1"
    account = candidates.candidates[0].accounts[0]
    assert (account.element_id, account.code, account.name) == (
      "el_ap",
      "2000",
      "Accounts Payable",
    )
    assert "accounts {" in mock_execute.call_args[0][1]
    mock_execute.return_value = {"dischargeCandidates": None}
    assert client.get_discharge_candidates(graph_id, "evt_x") is None


# ── Compute metrics ────────────────────────────────────────────────────


@pytest.mark.unit
class TestComputeMetrics:
  @patch("robosystems_client.clients.ledger_client.op_compute_metrics")
  def test_compute_metrics(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "compute-metrics",
      {
        "structure_id": "struct_m",
        "period_end": "2026-06-30",
        "computed": [{"element_id": "el_ratio", "value": 1.5}],
        "skipped": [],
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.compute_metrics(
      graph_id, {"structure_id": "struct_m", "period_end": "2026-06-30"}
    )
    assert result["computed"][0]["element_id"] == "el_ratio"
    assert mock_op.call_args.kwargs["graph_id"] == graph_id
    body = mock_op.call_args.kwargs["body"]
    assert body.structure_id == "struct_m"
    assert body.period_end.isoformat() == "2026-06-30"
    assert mock_op.call_args.kwargs["idempotency_key"] is UNSET

  @patch("robosystems_client.clients.ledger_client.op_compute_metrics")
  def test_compute_metrics_forwards_scenario_and_idempotency_key(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("compute-metrics", {"computed": [], "skipped": []})
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    client.compute_metrics(
      graph_id,
      {
        "structure_id": "struct_m",
        "period_end": "2026-06-30",
        "scenario_id": "struct_fc",
      },
      idempotency_key="idem-metrics-1",
    )
    body = mock_op.call_args.kwargs["body"]
    assert body.scenario_id == "struct_fc"
    assert mock_op.call_args.kwargs["idempotency_key"] == "idem-metrics-1"


# ── Cross-graph share controls ─────────────────────────────────────────
#
# Sharing is authorized capability-style — whoever holds a graph's id can
# copy a published report into it — so the recipient's exit (block, purge)
# and the sender's (revoke) are what make the model sound.


@pytest.mark.unit
class TestShareControls:
  @patch("robosystems_client.clients.ledger_client.op_block_source_graph")
  def test_block_source_graph_unwraps_envelope(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "block-source-graph",
      {
        "block": {
          "id": "blk_1",
          "source_graph_id": "kg_sender",
          "source_graph_name": "Acme Inc",
          "blocked_by": "usr_1",
          "blocked_at": "2026-08-09T12:00:00Z",
          "reason": None,
        },
        "already_blocked": False,
        "purged_report_count": 0,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.block_source_graph(graph_id, "kg_sender")
    assert result["block"]["source_graph_id"] == "kg_sender"
    assert result["already_blocked"] is False
    assert result["purged_report_count"] == 0
    body = mock_op.call_args.kwargs["body"]
    assert body.source_graph_id == "kg_sender"
    assert body.purge is False
    # An omitted reason must not be sent as an explicit null.
    assert body.reason is UNSET

  @patch("robosystems_client.clients.ledger_client.op_block_source_graph")
  def test_block_source_graph_forwards_purge_and_reason(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "block-source-graph",
      {
        "block": {
          "id": "blk_1",
          "source_graph_id": "kg_sender",
          "source_graph_name": None,
          "blocked_by": "usr_1",
          "blocked_at": "2026-08-09T12:00:00Z",
          "reason": "No longer a shareholder.",
        },
        "already_blocked": True,
        "purged_report_count": 3,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.block_source_graph(
      graph_id, "kg_sender", reason="No longer a shareholder.", purge=True
    )
    assert result["already_blocked"] is True
    assert result["purged_report_count"] == 3
    body = mock_op.call_args.kwargs["body"]
    assert body.purge is True
    assert body.reason == "No longer a shareholder."

  @patch("robosystems_client.clients.ledger_client.op_unblock_source_graph")
  def test_unblock_source_graph(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "unblock-source-graph",
      {
        "id": "blk_1",
        "source_graph_id": "kg_sender",
        "source_graph_name": "Acme Inc",
        "blocked_by": "usr_1",
        "blocked_at": "2026-08-09T12:00:00Z",
        "reason": None,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.unblock_source_graph(graph_id, "kg_sender")
    assert result["source_graph_id"] == "kg_sender"
    assert mock_op.call_args.kwargs["body"].source_graph_id == "kg_sender"

  @patch("robosystems_client.clients.ledger_client.op_revoke_report_share")
  def test_revoke_report_share(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "revoke-report-share",
      {
        "report_id": "rpt_1",
        "target_graph_id": "kg_recipient",
        "revoked_at": "2026-08-09T12:00:00Z",
        "copy_deleted": True,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.revoke_report_share(graph_id, "rpt_1", "kg_recipient")
    assert result["copy_deleted"] is True
    assert result["target_graph_id"] == "kg_recipient"
    body = mock_op.call_args.kwargs["body"]
    assert body.report_id == "rpt_1"
    assert body.target_graph_id == "kg_recipient"

  @patch("robosystems_client.clients.ledger_client.op_revoke_report_share")
  def test_revoke_report_share_when_recipient_already_deleted(
    self, mock_op, mock_config, graph_id
  ):
    """Not an error — the recipient exercising their own exit first still
    leaves the sender's record honest."""
    envelope = _envelope(
      "revoke-report-share",
      {
        "report_id": "rpt_1",
        "target_graph_id": "kg_recipient",
        "revoked_at": "2026-08-09T12:00:00Z",
        "copy_deleted": False,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)
    result = client.revoke_report_share(graph_id, "rpt_1", "kg_recipient")
    assert result["copy_deleted"] is False

  @patch("robosystems_client.clients.ledger_client.LedgerClient._query")
  def test_list_blocked_source_graphs(self, mock_query, mock_config, graph_id):
    mock_query.return_value = {
      "blockedSourceGraphs": {
        "blockedSourceGraphs": [
          {
            "id": "blk_1",
            "sourceGraphId": "kg_sender",
            "sourceGraphName": "Acme Inc",
            "blockedBy": "usr_1",
            "blockedAt": "2026-08-09T12:00:00Z",
            "reason": None,
          }
        ],
        "pagination": {"total": 1, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    page = client.list_blocked_source_graphs(graph_id)
    assert page is not None
    assert page.blocked_source_graphs[0].source_graph_id == "kg_sender"
    assert page.pagination.total == 1

  @patch("robosystems_client.clients.ledger_client.LedgerClient._query")
  def test_list_event_handlers(self, mock_query, mock_config, graph_id):
    mock_query.return_value = {
      "eventHandlers": {
        "eventHandlers": [
          {
            "id": "hdl_1",
            "name": "Stripe payouts",
            "description": None,
            "eventType": "bank_transaction",
            "eventCategory": None,
            "matchSource": "stripe",
            "matchAgentType": None,
            "matchResourceType": None,
            "matchMetadataExpression": None,
            "transactionTemplate": {"transactions": []},
            "priority": 10,
            "isActive": True,
            "origin": "tenant",
            "suggestedBy": "ai",
            "confidence": None,
            "approvedBy": None,
            "approvedAt": None,
            "awaitingApproval": True,
            "createdAt": None,
            "updatedAt": None,
            "createdBy": "usr_1",
          }
        ],
        "pagination": {"total": 1, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    page = client.list_event_handlers(graph_id, awaiting_approval=True)
    assert page is not None
    assert page.event_handlers[0].awaiting_approval is True
    assert page.event_handlers[0].transaction_template == {"transactions": []}
    assert mock_query.call_args.args[2] == {
      "eventType": None,
      "isActive": None,
      "awaitingApproval": True,
      "limit": 100,
      "offset": 0,
    }

  @patch("robosystems_client.clients.ledger_client.LedgerClient._query")
  def test_get_allocation_share(self, mock_query, mock_config, graph_id):
    mock_query.return_value = {
      "allocationShare": {
        "entityId": "ent_cafe",
        "entityName": "Harbor Café",
        "period": "2026-08",
        "consolidationMethod": "full",
        "ownershipPct": 70.0,
        "outsidePct": 30.0,
        "monthResult": 182500,
        "proRataAmount": 54750,
        "override": {
          "period": "2026-08",
          "amount": 100000,
          "percentage": None,
          "basis": "Preferred return",
          "setBy": "usr_1",
        },
        "effectiveAmount": 100000,
        "closed": False,
      }
    }
    client = LedgerClient(mock_config)
    share = client.get_allocation_share(graph_id, "ent_cafe", "2026-08")
    assert share is not None
    assert (share.pro_rata_amount, share.effective_amount) == (54750, 100000)
    assert share.override is not None and share.override.basis == "Preferred return"
    assert mock_query.call_args.args[2] == {"entityId": "ent_cafe", "period": "2026-08"}

  @patch("robosystems_client.clients.ledger_client.LedgerClient._query")
  def test_list_allocation_overrides(self, mock_query, mock_config, graph_id):
    mock_query.return_value = {
      "allocationOverrides": {
        "entityId": "ent_cafe",
        "overrides": [
          {
            "period": "2026-08",
            "amount": None,
            "percentage": 40.0,
            "basis": "Waterfall",
            "setBy": "usr_1",
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    overrides = client.list_allocation_overrides(graph_id, "ent_cafe")
    assert [o.period for o in overrides] == ["2026-08"]
    mock_query.return_value = {"allocationOverrides": None}
    assert client.list_allocation_overrides(graph_id, "ent_cafe") == []

  @patch("robosystems_client.clients.ledger_client.LedgerClient._query")
  def test_list_report_shares(self, mock_query, mock_config, graph_id):
    mock_query.return_value = {
      "reportShares": {
        "reportShares": [
          {
            "id": "share_2",
            "reportId": "rpt_1",
            "targetGraphId": "kg_recipient",
            "targetGraphName": "Harbor Fund",
            "sharedBy": "usr_1",
            "sharedAt": "2026-10-01T12:00:00Z",
            "revokedAt": None,
            "factCount": 47,
          },
          {
            "id": "share_1",
            "reportId": "rpt_1",
            "targetGraphId": "kg_recipient",
            "targetGraphName": "Harbor Fund",
            "sharedBy": "usr_1",
            "sharedAt": "2026-09-01T12:00:00Z",
            "revokedAt": "2026-09-15T12:00:00Z",
            "factCount": 40,
          },
        ],
        "pagination": {"total": 2, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    page = client.list_report_shares(graph_id, report_id="rpt_1", include_revoked=True)
    assert page is not None
    assert [s.id for s in page.report_shares] == ["share_2", "share_1"]
    assert page.report_shares[0].revoked_at is None
    assert page.report_shares[1].revoked_at is not None
    assert page.report_shares[0].fact_count == 47
    assert page.pagination.total == 2
    assert mock_query.call_args.args[2] == {
      "reportId": "rpt_1",
      "includeRevoked": True,
      "limit": 100,
      "offset": 0,
    }

  @patch("robosystems_client.clients.ledger_client.LedgerClient._query")
  def test_list_report_shares_defaults_to_live_shares_of_every_report(
    self, mock_query, mock_config, graph_id
  ):
    mock_query.return_value = {
      "reportShares": {
        "reportShares": [],
        "pagination": {"total": 0, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = LedgerClient(mock_config)
    page = client.list_report_shares(graph_id)
    assert page is not None
    assert page.report_shares == []
    assert mock_query.call_args.args[2]["reportId"] is None
    assert mock_query.call_args.args[2]["includeRevoked"] is False


# ── Chart of accounts ─────────────────────────────────────────────────


@pytest.mark.unit
class TestIndustries:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_industries(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "industries": [
        {
          "id": "technology",
          "parentId": None,
          "level": "sector",
          "label": "Technology",
          "path": ["Technology"],
          "carried": False,
          "replacedBy": None,
        },
        {
          "id": "technology/software",
          "parentId": "technology",
          "level": "subsector",
          "label": "Software",
          "path": ["Technology", "Software"],
          "carried": False,
          "replacedBy": None,
        },
      ]
    }
    client = LedgerClient(mock_config)
    industries = client.list_industries(graph_id)
    assert [i.id for i in industries] == ["technology", "technology/software"]
    assert industries[1].parent_id == "technology"
    assert industries[1].path == ["Technology", "Software"]


@pytest.mark.unit
class TestChartOfAccountsOps:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_chart_templates(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "chartTemplates": [
        {
          "key": "saas",
          "displayName": "SaaS / subscription software",
          "description": "Recurring revenue …",
          "accountCount": 20,
        },
        {
          "key": "product",
          "displayName": "Product business (inventory and COGS)",
          "description": "Goods sold …",
          "accountCount": 27,
        },
      ]
    }
    client = LedgerClient(mock_config)
    templates = client.list_chart_templates(graph_id)
    assert [t.key for t in templates] == ["saas", "product"]
    assert templates[0].display_name == "SaaS / subscription software"
    assert templates[1].account_count == 27

  @patch("robosystems_client.clients.ledger_client.op_initialize_chart_of_accounts")
  def test_initialize_chart_of_accounts(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "initialize-chart-of-accounts",
      {
        "taxonomy_id": "tax_new",
        "name": "Chart of Accounts",
        "template": "saas",
        "entity_type": "llc",
        "elements_created": 20,
        "mappings_created": 20,
        "frameworks": ["rs-gaap"],
        "unresolved": [],
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)

    result = client.initialize_chart_of_accounts(graph_id, "saas", entity_type="llc")

    body = mock_op.call_args.kwargs["body"]
    assert body.template.value == "saas"
    assert body.entity_type == "llc"
    # dict mocks come back as a plain dict (see LedgerClient._typed_result)
    assert result["taxonomy_id"] == "tax_new"
    assert result["frameworks"] == ["rs-gaap"]
    assert result["mappings_created"] == 20

  def test_initialize_chart_of_accounts_rejects_unknown_template(
    self, mock_config, graph_id
  ):
    client = LedgerClient(mock_config)
    with pytest.raises(ValueError):
      client.initialize_chart_of_accounts(graph_id, "retail")


# ── Reconciliations ────────────────────────────────────────────────────

_RECONCILIATION = {
  "structure_id": "struct_loan",
  "name": "Equipment Loan (statement)",
  "scope": "account",
  "method": "statement",
  "element_id": "elem_loan",
  "required_for_close": False,
  "materiality": 0.0,
  "period": "2026-08",
  "as_of": "2026-08-31",
  "status": "reconciled",
  "unreconciled_difference": 0.0,
  "review_required": False,
  "separate_reviewer": False,
  "components": [],
  "differences": [],
}


@pytest.mark.unit
class TestLedgerReconciliations:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_reconciliations(self, mock_execute, mock_config, graph_id):
    component = {
      "name": "Statement ending 2026-08-31",
      "amount": 4800.0,
      "kind": "statement",
      "postingDate": None,
      "entryId": None,
      "structureId": None,
      "eventId": "evt_1",
      "documentId": None,
      "note": None,
    }
    mock_execute.return_value = {
      "reconciliations": {
        "period": "2026-08",
        "asOf": "2026-08-31",
        "notes": [],
        "reconciliations": [
          {
            "structureId": "struct_loan",
            "name": "Equipment Loan (statement)",
            "scope": "account",
            "method": "statement",
            "elementId": "elem_loan",
            "requiredForClose": False,
            "materiality": 0.0,
            "statementCycle": "monthly",
            "period": "2026-08",
            "asOf": "2026-08-31",
            "status": "unreconciled",
            "unreconciledDifference": 200.0,
            "accountsCompared": None,
            "accountsDifferent": None,
            "ledgerBalance": 5000.0,
            "independentBalance": 4800.0,
            "balanceAsOf": "2026-08-31",
            "components": [component],
            "rollForward": None,
            "source": "statement",
            "comparedAt": "2026-09-02T08:00:00Z",
            "factSetId": "fs_1",
            "comparedBy": "usr_1",
            "comparedVia": "operation",
            "reviewRequired": False,
            "separateReviewer": False,
            "reviewedBy": None,
            "reviewedAt": None,
            "selfReviewed": None,
            "differences": [
              {
                "elementId": "elem_loan",
                "accountCode": "2100",
                "accountName": "Equipment Loan",
                "sourceAccountId": None,
                "statement": "balance_sheet",
                "ledgerBalance": 5000.0,
                "independentBalance": 4800.0,
                "difference": 200.0,
                "status": "different",
                "asOf": "2026-08-31",
                "components": [component],
                "rollForward": None,
              }
            ],
          }
        ],
      }
    }
    client = LedgerClient(mock_config)

    result = client.list_reconciliations(graph_id, "2026-08")

    assert result is not None
    (rec,) = result.reconciliations
    assert (rec.status, rec.unreconciled_difference) == ("unreconciled", 200.0)
    assert rec.components[0].event_id == "evt_1"
    assert (rec.statement_cycle, rec.roll_forward) == ("monthly", None)
    assert rec.differences[0].account_name == "Equipment Loan"
    assert mock_execute.call_args.args[2] == {"period": "2026-08"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_reconciliations_on_a_graph_without_a_ledger(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"reconciliations": None}
    client = LedgerClient(mock_config)
    assert client.list_reconciliations(graph_id, "2026-08") is None

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_reconciliations_carries_a_bank_statements_parts(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {
      "reconciliations": {
        "period": "2026-09",
        "asOf": "2026-09-30",
        "notes": [],
        "reconciliations": [
          {
            "structureId": "struct_cash",
            "name": "Checking (statement)",
            "scope": "account",
            "method": "statement",
            "elementId": "elem_cash",
            "requiredForClose": True,
            "materiality": 0.0,
            "statementCycle": "monthly",
            "period": "2026-09",
            "asOf": "2026-09-30",
            "status": "reconciled",
            "unreconciledDifference": 0.0,
            "accountsCompared": None,
            "accountsDifferent": None,
            "ledgerBalance": 1450.0,
            "independentBalance": 1450.0,
            "balanceAsOf": "2026-09-05",
            "components": [
              {
                "name": "Statement ending 2026-09-05",
                "amount": 1500.0,
                "kind": "statement",
                "postingDate": None,
                "entryId": None,
                "structureId": None,
                "eventId": "evt_1",
                "documentId": "doc_1",
                "note": None,
              },
              {
                "name": "Vendor payment",
                "amount": -50.0,
                "kind": "outstanding",
                "postingDate": "2026-09-04",
                "entryId": "je_1",
                "structureId": None,
                "eventId": None,
                "documentId": None,
                "note": None,
              },
            ],
            "rollForward": {
              "statementAsOf": "2026-09-05",
              "through": "2026-09-30",
              "bankLines": 1,
              "bankActivity": -200.0,
              "bankBalance": 1300.0,
              "ledgerBalance": 1250.0,
              "outstanding": -50.0,
              "feedBalance": 1300.0,
              "feedBalanceReadOn": "2026-10-03",
            },
            "source": "statement",
            "comparedAt": "2026-10-10T08:00:00Z",
            "factSetId": "fs_1",
            "comparedBy": "usr_1",
            "comparedVia": "operation",
            "reviewRequired": False,
            "separateReviewer": False,
            "reviewedBy": None,
            "reviewedAt": None,
            "selfReviewed": None,
            "differences": [],
          }
        ],
      }
    }
    client = LedgerClient(mock_config)

    result = client.list_reconciliations(graph_id, "2026-09")

    assert result is not None
    (rec,) = result.reconciliations
    outstanding = rec.components[1]
    assert (outstanding.kind, outstanding.entry_id) == ("outstanding", "je_1")
    assert str(outstanding.posting_date) == "2026-09-04"
    assert rec.roll_forward is not None
    assert (rec.roll_forward.bank_balance, rec.roll_forward.outstanding) == (
      1300.0,
      -50.0,
    )

  @patch("robosystems_client.clients.ledger_client.op_preview_reconciliations")
  def test_preview_reconciliations_names_the_check(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "preview-reconciliations", {"period": "2026-08", "accounts_different": 1}
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)

    result = client.preview_reconciliations(
      graph_id, "2026-08", method="schedule_register", include_tied=True
    )

    assert result["accounts_different"] == 1
    body = mock_op.call_args.kwargs["body"].to_dict()
    assert body == {
      "period": "2026-08",
      "method": "schedule_register",
      "include_tied": True,
    }

  @patch("robosystems_client.clients.ledger_client.op_preview_reconciliations")
  def test_preview_reconciliations_leaves_the_method_to_the_server(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(
      _envelope("preview-reconciliations", {"period": "2026-08"})
    )
    client = LedgerClient(mock_config)

    client.preview_reconciliations(graph_id, "2026-08")

    assert mock_op.call_args.kwargs["body"].to_dict() == {"period": "2026-08"}

  def test_preview_reconciliations_refuses_an_unknown_check(
    self, mock_config, graph_id
  ):
    client = LedgerClient(mock_config)
    with pytest.raises(ValueError):
      client.preview_reconciliations(graph_id, "2026-08", method="guesswork")

  @patch("robosystems_client.clients.ledger_client.op_refresh_reconciliations")
  def test_refresh_reconciliations(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "refresh-reconciliations",
      {
        "period": "2026-08",
        "as_of": "2026-08-31",
        "notes": ["Source ledger (QuickBooks) was not compared."],
        "reconciliations": [_RECONCILIATION],
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)

    result = client.refresh_reconciliations(graph_id, "2026-08")

    assert result["notes"] == ["Source ledger (QuickBooks) was not compared."]
    assert mock_op.call_args.kwargs["body"].period == "2026-08"

  @patch("robosystems_client.clients.ledger_client.op_record_statement_balance")
  def test_record_statement_balance(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope("record-statement-balance", _RECONCILIATION)
    )
    client = LedgerClient(mock_config)

    result = client.record_statement_balance(
      graph_id,
      element_id="elem_loan",
      as_of="2026-08-31",
      balance=4800.0,
      document_id="doc_1",
    )

    assert result["status"] == "reconciled"
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "element_id": "elem_loan",
      "as_of": "2026-08-31",
      "balance": 4800.0,
      "document_id": "doc_1",
    }

  @patch("robosystems_client.clients.ledger_client.op_set_reconciliation_policy")
  def test_set_reconciliation_policy_sends_only_what_changes(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope(
      "set-reconciliation-policy",
      {
        "structure_id": "struct_loan",
        "required_for_close": True,
        "materiality": 0.0,
        "review_required": False,
        "separate_reviewer": False,
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = LedgerClient(mock_config)

    result = client.set_reconciliation_policy(
      graph_id, "struct_loan", required_for_close=True
    )

    assert result["required_for_close"] is True
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "structure_id": "struct_loan",
      "required_for_close": True,
    }

  @patch("robosystems_client.clients.ledger_client.op_set_reconciliation_policy")
  def test_set_reconciliation_policy_sets_a_statement_cycle(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(
      _envelope(
        "set-reconciliation-policy",
        {"structure_id": "struct_cash", "statement_cycle": "quarterly"},
      )
    )
    client = LedgerClient(mock_config)

    client.set_reconciliation_policy(
      graph_id, "struct_cash", statement_cycle="quarterly"
    )

    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "structure_id": "struct_cash",
      "statement_cycle": "quarterly",
    }

  @patch("robosystems_client.clients.ledger_client.op_set_reconciliation_policy")
  def test_set_reconciliation_policy_can_turn_a_setting_off(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(
      _envelope("set-reconciliation-policy", {"structure_id": "struct_loan"})
    )
    client = LedgerClient(mock_config)

    client.set_reconciliation_policy(
      graph_id, "struct_loan", required_for_close=False, materiality=0.0
    )

    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "structure_id": "struct_loan",
      "required_for_close": False,
      "materiality": 0.0,
    }

  @patch("robosystems_client.clients.ledger_client.op_sign_off_reconciliation")
  def test_sign_off_reconciliation(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope(
        "sign-off-reconciliation",
        {**_RECONCILIATION, "status": "reviewed", "reviewed_by": "usr_2"},
      )
    )
    client = LedgerClient(mock_config)

    result = client.sign_off_reconciliation(
      graph_id, "struct_loan", "2026-08", note="Agreed to the statement"
    )

    assert (result["status"], result["reviewed_by"]) == ("reviewed", "usr_2")
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "structure_id": "struct_loan",
      "period": "2026-08",
      "note": "Agreed to the statement",
    }

  @patch("robosystems_client.clients.ledger_client.op_refresh_reconciliations")
  def test_a_refusal_carries_the_server_response(self, mock_op, mock_config, graph_id):
    resp = Mock()
    resp.status_code = HTTPStatus.CONFLICT
    resp.content = b'{"detail":"Nothing to reconcile."}'
    mock_op.return_value = resp
    client = LedgerClient(mock_config)

    with pytest.raises(RuntimeError, match="Nothing to reconcile"):
      client.refresh_reconciliations(graph_id, "2026-08")


# ── Entity scope (multi-entity) ─────────────────────────────────────────


@pytest.mark.unit
class TestEntityScope:
  """``entity_id`` names one entity of the reporting group; omitted, a call
  is about the group parent and sends exactly what it sent before."""

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_entity_reads_the_group_parent_by_default(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"entity": None}
    client = LedgerClient(mock_config)
    assert client.get_entity(graph_id) is None
    assert mock_execute.call_args[0][2] is None

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_entity_forwards_entity_id(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {"entity": None}
    client = LedgerClient(mock_config)
    client.get_entity(graph_id, entity_id="ent_2")
    assert mock_execute.call_args[0][2] == {"entityId": "ent_2"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_fiscal_calendar_forwards_entity_id(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"fiscalCalendar": None}
    client = LedgerClient(mock_config)
    client.get_fiscal_calendar(graph_id, entity_id="ent_2")
    assert mock_execute.call_args[0][2] == {"entityId": "ent_2"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_period_close_status_forwards_entity_id(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"periodCloseStatus": None}
    client = LedgerClient(mock_config)
    client.get_period_close_status(
      graph_id, "2026-03-01", "2026-03-31", entity_id="ent_2"
    )
    assert mock_execute.call_args[0][2] == {
      "periodStart": "2026-03-01",
      "periodEnd": "2026-03-31",
      "entityId": "ent_2",
    }

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_accounts_strips_an_omitted_entity_id(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"accounts": None}
    client = LedgerClient(mock_config)
    client.list_accounts(graph_id)
    assert "entityId" not in mock_execute.call_args[0][2]
    client.list_accounts(graph_id, entity_id="ent_2")
    assert mock_execute.call_args[0][2]["entityId"] == "ent_2"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_reports_forwards_entity_id(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {"reports": {"reports": []}}
    client = LedgerClient(mock_config)
    client.list_reports(graph_id, entity_id="ent_2")
    assert mock_execute.call_args[0][2] == {"entityId": "ent_2"}

  @patch("robosystems_client.clients.ledger_client.op_close_period")
  def test_close_period_sends_entity_id_only_when_named(
    self, mock_op, mock_config, graph_id
  ):
    result = {"period": "2026-03", "entries_posted": 0, "fiscal_calendar": {}}
    mock_op.return_value = _mock_response(_envelope("close-period", result))
    client = LedgerClient(mock_config)
    client.close_period(graph_id, "2026-03")
    assert "entity_id" not in mock_op.call_args.kwargs["body"].to_dict()
    client.close_period(graph_id, "2026-03", entity_id="ent_2")
    assert mock_op.call_args.kwargs["body"].entity_id == "ent_2"

  @patch("robosystems_client.clients.ledger_client.op_set_close_target")
  def test_set_close_target_sends_entity_id(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(_envelope("set-close-target", {}))
    client = LedgerClient(mock_config)
    client.set_close_target(graph_id, "2026-03", entity_id="ent_2")
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "period": "2026-03",
      "entity_id": "ent_2",
    }

  @patch("robosystems_client.clients.ledger_client.op_change_calendar_start")
  def test_change_calendar_start(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope(
        "change-calendar-start",
        {"fiscal_calendar": {}, "periods_created": 7, "periods_removed": 0},
      )
    )
    client = LedgerClient(mock_config)
    result = client.change_calendar_start(
      graph_id, "2026-02", "history from February", entity_id="ent_2"
    )
    assert result["periods_created"] == 7
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "first_open_period": "2026-02",
      "note": "history from February",
      "entity_id": "ent_2",
    }

  @patch("robosystems_client.clients.ledger_client.op_record_statement_balance")
  @patch("robosystems_client.clients.ledger_client.op_refresh_reconciliations")
  @patch("robosystems_client.clients.ledger_client.op_preview_reconciliations")
  def test_reconciliation_calls_send_entity_id(
    self, mock_preview, mock_refresh, mock_record, mock_config, graph_id
  ):
    mock_preview.return_value = _mock_response(
      _envelope("preview-reconciliations", {"period": "2026-08", "rows": []})
    )
    mock_refresh.return_value = _mock_response(
      _envelope("refresh-reconciliations", {"period": "2026-08", "reconciliations": []})
    )
    mock_record.return_value = _mock_response(
      _envelope("record-statement-balance", _RECONCILIATION)
    )
    client = LedgerClient(mock_config)

    client.preview_reconciliations(graph_id, "2026-08", entity_id="ent_2")
    client.refresh_reconciliations(graph_id, "2026-08", entity_id="ent_2")
    client.record_statement_balance(
      graph_id,
      element_id="elem_cash",
      as_of="2026-08-31",
      balance=1200.0,
      entity_id="ent_2",
    )

    for mock in (mock_preview, mock_refresh, mock_record):
      assert mock.call_args.kwargs["body"].entity_id == "ent_2"

  @patch("robosystems_client.clients.ledger_client.op_reopen_period")
  def test_reopen_period_sends_entity_id(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(_envelope("reopen-period", {}))
    client = LedgerClient(mock_config)
    client.reopen_period(graph_id, "2026-03", "late invoice", entity_id="ent_2")
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "period": "2026-03",
      "reason": "late invoice",
      "entity_id": "ent_2",
    }

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_bank_accounts(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "bankAccounts": {
        "total": 1,
        "accounts": [
          {
            "id": "elem_chk",
            "code": "1010",
            "name": "Chase Checking ••1234",
            "kind": "bank",
            "balanceType": "debit",
            "isActive": True,
            "entityId": "ent_2",
            "entityName": "Cadence",
            "source": "plaid",
            "connectionId": "conn_plaid",
            "institution": "Chase",
            "feedAccountId": "acc_1",
            "feedAccountName": "Chase Checking ••1234",
            "feedAccountKind": "checking",
            "connectionStatus": "active",
            "lastSyncAt": "2026-10-07T12:00:00+00:00",
            "lastSyncStatus": "success",
          }
        ],
      }
    }
    client = LedgerClient(mock_config)
    page = client.list_bank_accounts(graph_id, entity_id="ent_2")
    assert mock_execute.call_args[0][2] == {"entityId": "ent_2"}
    assert page.total == 1
    assert page.accounts[0].feed_account_id == "acc_1"
    assert page.accounts[0].entity_name == "Cadence"
    assert page.accounts[0].connection_status == "active"

  @patch("robosystems_client.clients.ledger_client.op_link_bank_account")
  def test_link_bank_account_posts_the_body_and_unwraps_the_envelope(
    self, mock_op, mock_config, graph_id
  ):
    moved = {
      "connection_id": "conn_plaid",
      "provider": "plaid",
      "account_id": "acc_1",
      "element_id": "elem_sub",
      "previous_element_id": "elem_chk",
      "entity_id": "ent_2",
      "account_created": True,
      "events_repointed": 3,
      "events_unclassified": 1,
      "pairs_across_entities": 0,
      "changed": True,
    }
    mock_op.return_value = _mock_response(_envelope("link-bank-account", moved))
    client = LedgerClient(mock_config)
    result = client.link_bank_account(
      graph_id,
      {"connection_id": "conn_plaid", "account_id": "acc_1", "entity_id": "ent_2"},
    )
    assert mock_op.call_args.kwargs["graph_id"] == graph_id
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "connection_id": "conn_plaid",
      "account_id": "acc_1",
      "entity_id": "ent_2",
    }
    assert result["element_id"] == "elem_sub"
    assert result["account_created"] is True
    assert result["events_repointed"] == 3

  @patch("robosystems_client.clients.ledger_client.op_create_entity")
  def test_create_entity_posts_the_body_and_unwraps_the_envelope(
    self, mock_op, mock_config, graph_id
  ):
    created = {
      "id": "ent_2",
      "name": "Driftline Café LLC",
      "entity_type": "llc",
      "ticker": "DCL",
      "is_parent": False,
      "parent_entity_id": "ent_1",
      "ownership_pct": 100,
    }
    mock_op.return_value = _mock_response(_envelope("create-entity", created))
    client = LedgerClient(mock_config)
    entity = client.create_entity(
      graph_id,
      {"name": "Driftline Café LLC", "entity_type": "llc", "ownership_pct": 100},
    )
    assert mock_op.call_args.kwargs["graph_id"] == graph_id
    assert mock_op.call_args.kwargs["body"].to_dict() == {
      "name": "Driftline Café LLC",
      "entity_type": "llc",
      "ownership_pct": 100,
    }
    # A dict mock comes back as a dict (see ``_typed_result``); the SDK's
    # parsed envelope gives the attrs model in production.
    assert entity["id"] == "ent_2"
    assert entity["parent_entity_id"] == "ent_1"
    assert entity["ownership_pct"] == 100
    assert entity["is_parent"] is False


# ── Request fields the server accepts ─────────────────────────────────


def _sent_body(op_name: str, call):
  """Run ``call`` with the op and envelope handling stubbed; return the body."""
  with (
    patch(f"robosystems_client.clients.ledger_client.{op_name}") as op,
    patch.object(LedgerClient, "_call_op", return_value=Mock()),
    patch.object(LedgerClient, "_typed_result", return_value=Mock()),
  ):
    call()
  return op.call_args.kwargs["body"]


@pytest.mark.unit
class TestRequestFieldsReachTheServer:
  def test_evaluate_rules_names_its_entity(self, mock_config, graph_id):
    client = LedgerClient(mock_config)
    body = _sent_body(
      "op_evaluate_rules",
      lambda: client.evaluate_rules(graph_id, "str_1", entity_id="ent_sub"),
    )
    assert body.entity_id == "ent_sub"

  def test_link_entity_taxonomy_names_its_entity(self, mock_config, graph_id):
    client = LedgerClient(mock_config)
    body = _sent_body(
      "op_link_entity_taxonomy",
      lambda: client.link_entity_taxonomy(graph_id, "tax_1", entity_id="ent_sub"),
    )
    assert body.entity_id == "ent_sub"

  def test_a_remap_names_the_arc_it_replaces(self, mock_config, graph_id):
    client = LedgerClient(mock_config)
    body = _sent_body(
      "op_create_mapping_association",
      lambda: client.create_mapping_association(
        graph_id,
        "map_1",
        "el_from",
        "el_to",
        replaces_association_id="assoc_old",
        reason="Reclassified to current",
      ),
    )
    assert body.replaces_association_id == "assoc_old"
    assert body.reason == "Reclassified to current"

  def test_a_schedule_takes_its_own_watermark(self, mock_config, graph_id):
    client = LedgerClient(mock_config)
    body = _sent_body(
      "op_create_information_block",
      lambda: client.create_schedule(
        graph_id,
        name="Prepaid insurance",
        element_ids=["el_1"],
        period_start="2026-01-01",
        period_end="2026-12-31",
        monthly_amount=1000,
        debit_element_id="el_exp",
        credit_element_id="el_prepaid",
        closed_through="2026-06-30",
      ),
    )
    assert str(body.payload.closed_through) == "2026-06-30"

  def test_a_journal_entry_carries_write_back_and_settlements(
    self, mock_config, graph_id
  ):
    client = LedgerClient(mock_config)
    body = _sent_body(
      "op_create_event_block",
      lambda: client.create_journal_entry(
        graph_id,
        posting_date="2026-03-31",
        memo="Align to QuickBooks",
        line_items=[
          {"element_id": "a", "debit_amount": 100, "credit_amount": 0},
          {"element_id": "b", "debit_amount": 0, "credit_amount": 100},
        ],
        publish_to_source=False,
        resolves_reconciling_items=["evt_1", {"event_id": "evt_2"}],
      ),
    )
    metadata = body.metadata.to_dict()
    assert metadata["publish_to_source"] is False
    assert metadata["resolves_reconciling_items"] == ["evt_1", {"event_id": "evt_2"}]


@pytest.mark.unit
class TestReadsTheTSClientReads:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_event_handler(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {"eventHandler": None}
    client = LedgerClient(mock_config)
    assert client.get_event_handler(graph_id, "eh_1") is None
    assert "eventHandler(id: $id)" in mock_execute.call_args[0][1]
    assert mock_execute.call_args[0][2] == {"id": "eh_1"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_agents_none_means_all(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {"agents": []}
    client = LedgerClient(mock_config)
    client.list_agents(graph_id, is_active=None)
    assert mock_execute.call_args[0][2]["isActive"] is None
    client.list_agents(graph_id)
    assert mock_execute.call_args[0][2]["isActive"] is True

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_the_calendar_reads_unmapped_accounts(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"fiscalCalendar": None}
    LedgerClient(mock_config).get_fiscal_calendar(graph_id)
    sent = mock_execute.call_args[0][1]
    assert "unmappedAccountCount" in sent and "unmappedAccountSample" in sent

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_block_lists_carry_chart_forecast_and_scenario(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"informationBlocks": []}
    LedgerClient(mock_config).list_information_blocks(graph_id)
    sent = mock_execute.call_args[0][1]
    for field in ("chart", "forecast", "itemType", "scenarioId"):
      assert field in sent, field

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_report_packages_carry_chart_forecast_and_scenario(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"reportPackage": None}
    LedgerClient(mock_config).get_report_package(graph_id, "rpt_1")
    sent = mock_execute.call_args[0][1]
    for field in ("chart", "forecast", "itemType", "scenarioId"):
      assert field in sent, field
