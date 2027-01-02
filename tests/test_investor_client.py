"""Unit tests for InvestorClient.

Mirrors the LedgerClient test pattern: GraphQL reads patched at
`GraphQLClient.execute`, REST writes patched at the `op_*` imports on
`investor_client`.
"""

from __future__ import annotations

from http import HTTPStatus
from unittest.mock import Mock, patch

import pytest

from robosystems_client.clients.investor_client import InvestorClient
from robosystems_client.models.operation_envelope import OperationEnvelope
from robosystems_client.models.operation_envelope_status import OperationEnvelopeStatus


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


_SAMPLE_BLOCK_RESULT = {
  "id": "port_new",
  "name": "New Fund",
  "description": None,
  "strategy": "growth",
  "inception_date": "2026-01-01",
  "base_currency": "USD",
  "owner": {"id": "ent_owner", "name": "Family Office", "source_graph_id": None},
  "positions": [
    {
      "id": "pos_new",
      "quantity": 100,
      "quantity_type": "shares",
      "cost_basis_dollars": 1000,
      "current_value_dollars": None,
      "valuation_date": None,
      "valuation_source": None,
      "acquisition_date": "2026-01-01",
      "status": "active",
      "notes": None,
      "security": {
        "id": "sec_1",
        "name": "Series A Preferred",
        "security_type": "common_stock",
        "security_subtype": None,
        "is_active": True,
        "issuer": {"id": "ent_issuer", "name": "ACME", "source_graph_id": "kg_acme"},
        "source_graph_id": "kg_acme",
      },
    }
  ],
  "total_cost_basis_dollars": 1000,
  "total_current_value_dollars": None,
  "active_position_count": 1,
  "created_at": "2026-04-14T00:00:00Z",
  "updated_at": "2026-04-14T00:00:00Z",
}


@pytest.mark.unit
class TestInvestorClientInit:
  def test_initialization(self, mock_config):
    client = InvestorClient(mock_config)
    assert client.base_url == "http://localhost:8000"
    assert client.token == "test-api-key"

  def test_no_token_raises(self, mock_config):
    mock_config["token"] = None
    client = InvestorClient(mock_config)
    with pytest.raises(RuntimeError, match="No API key"):
      client._get_client()


# ── Portfolio reads ────────────────────────────────────────────────────


@pytest.mark.unit
class TestPortfolioReads:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_portfolios(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "portfolios": {
        "portfolios": [
          {
            "id": "port_1",
            "name": "Seed Fund I",
            "description": None,
            "strategy": "early-stage",
            "inceptionDate": "2024-01-01",
            "baseCurrency": "USD",
            "createdAt": "2024-01-01T00:00:00Z",
            "updatedAt": "2024-01-01T00:00:00Z",
          }
        ],
        "pagination": {"total": 1, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = InvestorClient(mock_config)
    result = client.list_portfolios(graph_id)
    assert result is not None
    assert len(result.portfolios) == 1
    assert result.portfolios[0].name == "Seed Fund I"
    assert result.portfolios[0].base_currency == "USD"

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_portfolio_block_missing(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {"portfolioBlock": None}
    client = InvestorClient(mock_config)
    assert client.get_portfolio_block(graph_id, "port_x") is None

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_portfolio_block_found(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "portfolioBlock": {
        "id": "port_1",
        "name": "Seed Fund I",
        "description": None,
        "strategy": "early-stage",
        "inceptionDate": "2024-01-01",
        "baseCurrency": "USD",
        "owner": {"id": "ent_owner", "name": "FO", "sourceGraphId": None},
        "positions": [],
        "totalCostBasisDollars": 0,
        "totalCurrentValueDollars": None,
        "activePositionCount": 0,
        "markedPositionCount": 0,
        "currentValueIsPartial": False,
        "createdAt": "2024-01-01T00:00:00Z",
        "updatedAt": "2024-01-01T00:00:00Z",
      }
    }
    client = InvestorClient(mock_config)
    result = client.get_portfolio_block(graph_id, "port_1")
    assert result is not None
    assert result.id == "port_1"
    assert result.owner.name == "FO"
    assert result.positions == []


# ── Portfolio block writes ─────────────────────────────────────────────


@pytest.mark.unit
class TestPortfolioBlockWrites:
  @patch("robosystems_client.clients.investor_client.op_create_portfolio_block")
  def test_create_portfolio_block(self, mock_op, mock_config, graph_id):
    envelope = _envelope("create-portfolio-block", _SAMPLE_BLOCK_RESULT)
    mock_op.return_value = _mock_response(envelope)
    client = InvestorClient(mock_config)
    result = client.create_portfolio_block(
      graph_id,
      {
        "portfolio": {"name": "New Fund", "strategy": "growth"},
        "positions": [{"security_id": "sec_1", "quantity": 100, "cost_basis": 100000}],
      },
    )
    assert result["id"] == "port_new"
    assert result["owner"]["name"] == "Family Office"
    assert len(result["positions"]) == 1

  @patch("robosystems_client.clients.investor_client.op_update_portfolio_block")
  def test_update_portfolio_block_merges_id(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "update-portfolio-block", {**_SAMPLE_BLOCK_RESULT, "name": "Renamed Fund"}
    )
    mock_op.return_value = _mock_response(envelope)
    client = InvestorClient(mock_config)
    result = client.update_portfolio_block(
      graph_id,
      "port_1",
      {
        "portfolio": {"name": "Renamed Fund"},
        "positions": {"dispose": [{"id": "pos_old"}]},
      },
    )
    assert result["name"] == "Renamed Fund"
    body = mock_op.call_args.kwargs["body"]
    assert body.portfolio_id == "port_1"

  @patch("robosystems_client.clients.investor_client.op_delete_portfolio_block")
  def test_delete_portfolio_block_default_no_confirm(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("delete-portfolio-block", {"deleted": True})
    mock_op.return_value = _mock_response(envelope)
    client = InvestorClient(mock_config)
    result = client.delete_portfolio_block(graph_id, "port_1")
    assert result["deleted"] is True
    body = mock_op.call_args.kwargs["body"]
    assert body.confirm_active_positions is False

  @patch("robosystems_client.clients.investor_client.op_delete_portfolio_block")
  def test_delete_portfolio_block_confirm_flag(self, mock_op, mock_config, graph_id):
    envelope = _envelope("delete-portfolio-block", {"deleted": True})
    mock_op.return_value = _mock_response(envelope)
    client = InvestorClient(mock_config)
    client.delete_portfolio_block(graph_id, "port_1", confirm_active_positions=True)
    body = mock_op.call_args.kwargs["body"]
    assert body.confirm_active_positions is True

  @patch("robosystems_client.clients.investor_client.op_delete_portfolio_block")
  def test_delete_portfolio_block_stubs_when_result_is_none(
    self, mock_op, mock_config, graph_id
  ):
    envelope = _envelope("delete-portfolio-block", None)
    mock_op.return_value = _mock_response(envelope)
    client = InvestorClient(mock_config)
    result = client.delete_portfolio_block(graph_id, "port_1")
    assert result == {"deleted": True}


# ── Securities ─────────────────────────────────────────────────────────


@pytest.mark.unit
class TestSecurities:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_securities_forwards_entity_filter(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {
      "securities": {
        "securities": [],
        "pagination": {"total": 0, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = InvestorClient(mock_config)
    client.list_securities(graph_id, entity_id="ent_1")
    variables = mock_execute.call_args[0][2]
    assert variables["entityId"] == "ent_1"
    # None filters are stripped so Strawberry sees them as "not provided"
    assert "securityType" not in variables
    assert "isActive" not in variables

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_securities_all_none_filters_stripped(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {
      "securities": {
        "securities": [],
        "pagination": {"total": 0, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = InvestorClient(mock_config)
    client.list_securities(graph_id)
    variables = mock_execute.call_args[0][2]
    # Pagination defaults stay; every optional filter is gone.
    assert variables == {"limit": 100, "offset": 0}

  @patch("robosystems_client.clients.investor_client.op_create_security")
  def test_create_security(self, mock_op, mock_config, graph_id):
    envelope = _envelope(
      "create-security",
      {
        "id": "sec_new",
        "name": "Series A Preferred",
        "security_type": "equity",
        "entity_id": "ent_1",
      },
    )
    mock_op.return_value = _mock_response(envelope)
    client = InvestorClient(mock_config)
    result = client.create_security(
      graph_id,
      {
        "name": "Series A Preferred",
        "security_type": "equity",
        "entity_id": "ent_1",
      },
    )
    assert result["id"] == "sec_new"


# ── Issuers and received reports ───────────────────────────────────────


@pytest.mark.unit
class TestReceivedReports:
  @patch("robosystems_client.clients.investor_client.op_create_issuer")
  def test_create_issuer(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope("create-issuer", {"id": "ent_new", "name": "Acme Co"})
    )
    client = InvestorClient(mock_config)
    result = client.create_issuer(graph_id, {"name": "Acme Co"})
    assert result["id"] == "ent_new"
    assert mock_op.call_args.kwargs["body"].name == "Acme Co"

  @patch("robosystems_client.clients.investor_client.op_ingest_report")
  def test_ingest_report(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope(
        "ingest-report",
        {"dry_run": True, "entity_id": "ent_new", "fact_count": 2},
      )
    )
    client = InvestorClient(mock_config)
    result = client.ingest_report(
      graph_id,
      {
        "entity_id": "ent_new",
        "dry_run": True,
        "report": {
          "period_end": "2026-10-31",
          "kind": "monthly-package",
          "sections": [{"name": "Balance Sheet", "block_type": "balance_sheet"}],
          "facts": [
            {
              "concept": "rs-gaap:Assets",
              "value": 1,
              "end": "2026-10-31",
              "unit": "USD",
            }
          ],
        },
      },
    )
    assert result["fact_count"] == 2
    sent = mock_op.call_args.kwargs["body"]
    assert sent.entity_id == "ent_new"
    assert sent.to_dict()["report"]["facts"][0]["concept"] == "rs-gaap:Assets"


# ── Standardization ────────────────────────────────────────────────────


_WRITES = [
  (
    "create_report_upload",
    "create-report-upload",
    {"file_name": "report.holon.jsonld.gz"},
    {"upload_id": "upl_1", "upload_url": "https://example.com/put"},
    lambda sent: sent.file_name == "report.holon.jsonld.gz",
  ),
  (
    "set_report_mapping",
    "set-report-mapping",
    {
      "entity_id": "ent_1",
      "target_taxonomy_id": "tax_1",
      "rules": [{"target": "fw:Revenue", "terms": [{"element": "co:Sales"}]}],
    },
    {"mapping_id": "str_1", "version": 1, "status": "draft"},
    lambda sent: sent.to_dict()["rules"][0]["target"] == "fw:Revenue",
  ),
  (
    "preview_report_mapping",
    "preview-report-mapping",
    {"mapping_id": "str_1", "report_id": "rpt_1"},
    {"mapping_id": "str_1", "by_period": []},
    lambda sent: sent.report_id == "rpt_1",
  ),
  (
    "review_report_mapping",
    "review-report-mapping",
    {"mapping_id": "str_1", "status": "reviewed", "note": "Read against the filing"},
    {"mapping_id": "str_1", "status": "reviewed"},
    lambda sent: sent.to_dict()["status"] == "reviewed",
  ),
  (
    "standardize_report",
    "standardize-report",
    {"report_id": "rpt_1", "mapping_id": "str_1", "dry_run": True},
    {"report_id": None, "checks": []},
    lambda sent: sent.dry_run is True and sent.mapping_id == "str_1",
  ),
  (
    "adjust_report",
    "adjust-report",
    {
      "report_id": "rpt_2",
      "element": "fw:Costs",
      "amount": -40,
      "reason": "A one-off cost",
    },
    {"report_id": "rpt_2", "adjustments": [{"id": "adj_1"}]},
    lambda sent: sent.amount == -40 and sent.element == "fw:Costs",
  ),
  (
    "dispose_check",
    "dispose-check",
    {"report_id": "rpt_1", "total": "co:Total", "reason": "Rounding in the source"},
    {"report_id": "rpt_1", "failing": 1, "disposed": 1},
    lambda sent: sent.total == "co:Total",
  ),
]


@pytest.mark.unit
class TestStandardizationWrites:
  @pytest.mark.parametrize(
    ("method", "operation", "body", "result", "sent_ok"),
    _WRITES,
    ids=[w[0] for w in _WRITES],
  )
  def test_each_write_sends_its_request_and_returns_the_result(
    self, mock_config, graph_id, method, operation, body, result, sent_ok
  ):
    with patch(f"robosystems_client.clients.investor_client.op_{method}") as mock_op:
      mock_op.return_value = _mock_response(_envelope(operation, result))
      returned = getattr(InvestorClient(mock_config), method)(graph_id, body)
    assert returned == result
    assert mock_op.call_args.kwargs["graph_id"] == graph_id
    assert sent_ok(mock_op.call_args.kwargs["body"])

  @patch("robosystems_client.clients.investor_client.op_set_report_mapping")
  def test_a_reporting_style_mapping_sends_fixes_and_no_rules(
    self, mock_op, mock_config, graph_id
  ):
    mock_op.return_value = _mock_response(
      _envelope(
        "set-report-mapping", {"mapping_id": "str_2", "version": 1, "status": "draft"}
      )
    )
    fix = {
      "statement": "balance",
      "line": "Vendor financing",
      "move": "is",
      "row": "style:OtherLiabilities",
    }
    InvestorClient(mock_config).set_report_mapping(
      graph_id,
      {"entity_id": "ent_1", "target_taxonomy_id": "tax_style", "fixes": [fix]},
    )
    sent = mock_op.call_args.kwargs["body"].to_dict()
    assert sent["fixes"] == [fix]
    assert "rules" not in sent

  @patch("robosystems_client.clients.investor_client.op_ingest_report")
  def test_ingest_report_by_upload_or_filing(self, mock_op, mock_config, graph_id):
    mock_op.return_value = _mock_response(
      _envelope("ingest-report", {"dry_run": True, "fact_count": 3})
    )
    client = InvestorClient(mock_config)
    client.ingest_report(graph_id, {"entity_id": "ent_1", "upload_id": "upl_1"})
    assert mock_op.call_args.kwargs["body"].upload_id == "upl_1"
    client.ingest_report(
      graph_id,
      {"entity_id": "ent_1", "filing": {"ticker": "EXMP", "fiscal_year": 2025}},
    )
    sent = mock_op.call_args.kwargs["body"].to_dict()
    assert sent["filing"] == {"ticker": "EXMP", "fiscal_year": 2025}


_CHECK = {
  "check": "Assets",
  "ok": True,
  "detail": "foots",
  "exact": True,
  "difference": 0.0,
}
_ENTRY = {
  "id": "adj_1",
  "element": "fw:Costs",
  "amount": -40.0,
  "reason": "A one-off cost",
  "category": None,
  "periodStart": None,
  "createdBy": "usr_1",
  "createdAt": "2026-01-02T00:00:00",
  "suggestedBy": None,
  "supersedes": None,
  "supersededBy": None,
  "withdrawnAt": None,
  "withdrawnBy": None,
  "acceptedBy": None,
  "acceptedAt": None,
}
_DISPOSITION = {
  "id": "dsp_1",
  "total": "co:Total",
  "calcGroup": "",
  "section": "Balance Sheet",
  "differences": {"2026-12-31": 1.0},
  "category": "rounding",
  "reason": "Rounding in the source",
  "createdBy": "usr_1",
  "createdAt": "2026-01-02T00:00:00",
  "suggestedBy": None,
  "supersedes": None,
  "supersededBy": None,
  "withdrawnAt": None,
  "withdrawnBy": None,
  "acceptedBy": None,
  "acceptedAt": None,
}


@pytest.mark.unit
class TestStandardizationReads:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_frameworks(self, mock_execute, mock_config, graph_id):
    block = {"id": "str_1", "name": "Income", "blockType": "income_statement"}
    mock_execute.return_value = {
      "frameworks": {
        "frameworks": [
          {
            "id": "tax_1",
            "name": "Own Framework",
            "version": "1",
            "statements": [{**block, "elementCount": 9}],
            "metricBlocks": [],
            "lineCount": 6,
            "totalCount": 3,
            "mappingCount": 2,
          }
        ]
      }
    }
    listed = InvestorClient(mock_config).list_frameworks(graph_id)
    assert listed is not None
    assert listed.frameworks[0].statements[0].block_type == "income_statement"
    assert listed.frameworks[0].mapping_count == 2

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_report_mappings_sends_only_the_filters_given(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {
      "reportMappings": {
        "mappings": [
          {
            "mappingId": "str_1",
            "entityId": "ent_1",
            "entityName": "Example Co",
            "targetTaxonomyId": "tax_1",
            "version": 2,
            "status": "draft",
            "reviewedBy": None,
            "reviewedAt": None,
            "ruleCount": 6,
            "standardizedReports": [
              {
                "reportId": "rpt_s",
                "sourceReportId": "rpt_r",
                "periodEnd": "2026-12-31",
                "mappingVersion": 2,
              }
            ],
          }
        ]
      }
    }
    listed = InvestorClient(mock_config).list_report_mappings(
      graph_id, entity_id="ent_1"
    )
    assert listed is not None
    assert listed.mappings[0].rule_count == 6
    (made,) = listed.mappings[0].standardized_reports
    assert (made.report_id, made.source_report_id, made.mapping_version) == (
      "rpt_s",
      "rpt_r",
      2,
    )
    assert mock_execute.call_args.args[2] == {"entityId": "ent_1"}

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_report_mapping(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "reportMapping": {
        "mappingId": "str_1",
        "entityId": "ent_1",
        "targetTaxonomyId": "tax_1",
        "version": 2,
        "status": "reviewed",
        "suggestedBy": "ai",
        "reviewedBy": "usr_1",
        "reviewedAt": "2026-01-02T00:00:00",
        "reviewNote": None,
        "periods": ["2026-12-31"],
        "rules": [
          {
            "target": "fw:Revenue",
            "name": "Revenue",
            "kind": "line",
            "values": {"2026-12-31": 100.0},
            "terms": [
              {
                "element": "co:Sales",
                "name": "Sales",
                "weight": 1.0,
                "values": {"2026-12-31": 100.0},
              }
            ],
            "absent": None,
            "note": None,
            "remainder": None,
            "computedFrom": None,
          }
        ],
        "ties": [
          {"target": "fw:Assets", "reported": [{"element": "co:TA", "weight": 1.0}]}
        ],
        "byPeriod": [{"periodEnd": "2026-12-31", "checks": [_CHECK], "left": []}],
        "problems": [],
      }
    }
    mapping = InvestorClient(mock_config).get_report_mapping(
      graph_id, "str_1", report_id="rpt_1", face_sections=["Balance Sheet"]
    )
    assert mapping is not None
    assert mapping.rules[0].terms[0].element == "co:Sales"
    assert mapping.by_period[0].checks[0].ok is True
    assert mock_execute.call_args.args[2] == {
      "mappingId": "str_1",
      "reportId": "rpt_1",
      "faceSections": ["Balance Sheet"],
    }

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_a_mapping_that_does_not_exist_is_none(
    self, mock_execute, mock_config, graph_id
  ):
    mock_execute.return_value = {"reportMapping": None}
    assert InvestorClient(mock_config).get_report_mapping(graph_id, "str_x") is None

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_standardization(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "standardization": {
        "reportId": "rpt_2",
        "entityId": "ent_1",
        "periodEnd": "2026-12-31",
        "sourceReportId": "rpt_1",
        "sourceMissing": False,
        "mappingId": "str_1",
        "mappingVersion": 2,
        "mappingStatus": "reviewed",
        "targetTaxonomyId": "tax_1",
        "targetVersion": "1",
        "checks": [_CHECK],
        "coverage": {"mapped": 6},
        "left": [
          {"element": "co:Other", "name": "Other", "value": 3.0, "isTotal": False}
        ],
        "problems": [],
        "warnings": [],
        "earlierPeriods": [
          {
            "periodStart": "2025-01-01",
            "periodEnd": "2025-12-31",
            "checks": [_CHECK],
            "problems": [],
            "warnings": [],
          }
        ],
      }
    }
    record = InvestorClient(mock_config).get_standardization(graph_id, "rpt_2")
    assert record is not None
    assert record.source_report_id == "rpt_1"
    assert record.left[0].is_total is False
    assert len(record.earlier_periods) == 1

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_adjusted_report(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "adjustedReport": {
        "reportId": "rpt_2",
        "entityId": "ent_1",
        "periodEnd": "2026-12-31",
        "scenarioId": "str_view",
        "adjustmentId": None,
        "adjustments": [_ENTRY],
        "lines": [
          {
            "element": "fw:Costs",
            "name": "Costs",
            "kind": "line",
            "reported": -600.0,
            "adjustment": 40.0,
            "adjusted": -560.0,
            "factId": "fct_2",
            "reportedFactId": "fct_1",
            "adjustmentIds": ["adj_1"],
            "weights": [1.0],
          }
        ],
        "notApplied": [],
        "metrics": [
          {
            "element": "fw:Margin",
            "name": "Margin",
            "reported": 0.2,
            "adjusted": 0.24,
            "factId": "fct_4",
            "reportedFactId": "fct_3",
            "formula": None,
            "sourceFactIds": ["fct_2"],
          }
        ],
      }
    }
    report = InvestorClient(mock_config).get_adjusted_report(
      graph_id, "rpt_2", period_end="2026-12-31"
    )
    assert report is not None
    assert report.lines[0].adjusted == -560.0
    assert report.metrics[0].adjusted == 0.24
    assert report.adjustments[0].accepted_by is None
    assert mock_execute.call_args.args[2] == {
      "reportId": "rpt_2",
      "periodEnd": "2026-12-31",
    }

  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_check_dispositions(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "checkDispositions": {
        "reportId": "rpt_1",
        "entityId": "ent_1",
        "dispositionId": None,
        "failing": 1,
        "disposed": 1,
        "accepted": 0,
        "checks": [
          {
            "total": "co:Total",
            "calcGroup": "",
            "section": "Balance Sheet",
            "message": "does not foot",
            "tolerance": 0.5,
            "differences": {"2026-12-31": 1.0},
            "holds": True,
            "disposition": _DISPOSITION,
          }
        ],
        "dispositions": [_DISPOSITION],
      }
    }
    standing = InvestorClient(mock_config).get_check_dispositions(graph_id, "rpt_1")
    assert standing is not None
    assert standing.checks[0].holds is True
    assert standing.checks[0].disposition is not None
    assert standing.checks[0].disposition.category == "rounding"
    assert standing.dispositions[0].id == "dsp_1"


# ── Positions (read-only) ──────────────────────────────────────────────


@pytest.mark.unit
class TestPositions:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_list_positions(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "positions": {
        "positions": [
          {
            "id": "pos_1",
            "portfolioId": "port_1",
            "securityId": "sec_1",
            "securityName": "Series A Preferred",
            "entityName": "ACME",
            "quantity": 100,
            "quantityType": "shares",
            "costBasis": 100000,
            "costBasisDollars": 1000,
            "currency": "USD",
            "currentValue": None,
            "currentValueDollars": None,
            "valuationDate": None,
            "valuationSource": None,
            "acquisitionDate": "2026-01-01",
            "dispositionDate": None,
            "status": "active",
            "notes": None,
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T00:00:00Z",
          }
        ],
        "pagination": {"total": 1, "limit": 100, "offset": 0, "hasMore": False},
      }
    }
    client = InvestorClient(mock_config)
    result = client.list_positions(graph_id)
    assert result is not None
    assert len(result.positions) == 1
    assert result.positions[0].cost_basis_dollars == 1000


# ── Holdings ───────────────────────────────────────────────────────────


@pytest.mark.unit
class TestHoldings:
  @patch("robosystems_client.graphql.client.GraphQLClient.execute")
  def test_get_holdings(self, mock_execute, mock_config, graph_id):
    mock_execute.return_value = {
      "holdings": {
        "totalEntities": 1,
        "totalPositions": 2,
        "holdings": [
          {
            "entityId": "ent_1",
            "entityName": "ACME",
            "sourceGraphId": None,
            "totalCostBasisDollars": 2000,
            "totalCurrentValueDollars": 2500,
            "positionCount": 2,
            "markedPositionCount": 1,
            "currentValueIsPartial": True,
            "securities": [
              {
                "securityId": "sec_1",
                "securityName": "Series A Preferred",
                "securityType": "equity",
                "quantity": 100,
                "quantityType": "shares",
                "costBasisDollars": 1000,
                "currentValueDollars": 1250,
              }
            ],
          }
        ],
      }
    }
    client = InvestorClient(mock_config)
    holdings = client.get_holdings(graph_id, "port_1")
    assert holdings is not None
    assert holdings.total_entities == 1
    assert holdings.holdings[0].securities[0].security_id == "sec_1"
