"""Investor Client for RoboSystems API.

High-level facade for the RoboInvestor domain: portfolios, securities,
positions, portfolio holdings aggregation, and the reports a fund receives:
loaded, standardized into a framework of its own, and adjusted. Same hybrid transport
pattern as `LedgerClient`:

- **Reads** go through GraphQL at `/extensions/{graph_id}/graphql`.
- **Writes** go through named operations at
  `/extensions/roboinvestor/{graph_id}/operations/{operation_name}`.

Every write returns an `OperationEnvelope`; the facade unwraps
`envelope.result` and returns the typed SDK class advertised on the
method's return-type annotation (e.g. ``PortfolioBlockEnvelope``,
``SecurityResponse``, ``DeleteResult``). In production the result is
the SDK's generated attrs class; in unit-test contexts using dict
mocks, the result is a plain dict — both surface fields the same way
in the JSON-serialized response.
"""

from __future__ import annotations

from http import HTTPStatus
from typing import Any

from ..api.robo_investor_standardization.adjust_report import (
  sync_detailed as op_adjust_report,
)
from ..api.robo_investor_received_reports.create_report_upload import (
  sync_detailed as op_create_report_upload,
)
from ..api.robo_investor_received_reports.dispose_check import (
  sync_detailed as op_dispose_check,
)
from ..api.robo_investor_standardization.preview_report_mapping import (
  sync_detailed as op_preview_report_mapping,
)
from ..api.robo_investor_standardization.review_report_mapping import (
  sync_detailed as op_review_report_mapping,
)
from ..api.robo_investor_standardization.set_report_mapping import (
  sync_detailed as op_set_report_mapping,
)
from ..api.robo_investor_standardization.standardize_report import (
  sync_detailed as op_standardize_report,
)
from ..api.robo_investor_received_reports.create_issuer import (
  sync_detailed as op_create_issuer,
)
from ..api.robo_investor_portfolios.create_portfolio_block import (
  sync_detailed as op_create_portfolio_block,
)
from ..api.robo_investor_portfolios.create_security import (
  sync_detailed as op_create_security,
)
from ..api.robo_investor_portfolios.delete_portfolio_block import (
  sync_detailed as op_delete_portfolio_block,
)
from ..api.robo_investor_portfolios.delete_security import (
  sync_detailed as op_delete_security,
)
from ..api.robo_investor_received_reports.ingest_report import (
  sync_detailed as op_ingest_report,
)
from ..api.robo_investor_portfolios.update_portfolio_block import (
  sync_detailed as op_update_portfolio_block,
)
from ..api.robo_investor_portfolios.update_security import (
  sync_detailed as op_update_security,
)
from ..client import AuthenticatedClient
from .retry import (
  DEFAULT_MAX_RETRIES,
  DEFAULT_RETRY_DELAY_MS,
  retrying_authenticated_client,
)
from ..graphql.client import GraphQLClient, strip_none_vars
from .token_utils import resolve_config_token
from ..graphql.generated.get_investor_adjusted_report import (
  GetInvestorAdjustedReport,
)
from ..graphql.generated.get_investor_adjusted_report import (
  GetInvestorAdjustedReportAdjustedReport as AdjustedReport,
)
from ..graphql.generated.get_investor_check_dispositions import (
  GetInvestorCheckDispositions,
)
from ..graphql.generated.get_investor_check_dispositions import (
  GetInvestorCheckDispositionsCheckDispositions as CheckDispositions,
)
from ..graphql.generated.get_investor_report_mapping import (
  GetInvestorReportMapping,
)
from ..graphql.generated.get_investor_report_mapping import (
  GetInvestorReportMappingReportMapping as ReportMapping,
)
from ..graphql.generated.get_investor_standardization import (
  GetInvestorStandardization,
)
from ..graphql.generated.get_investor_standardization import (
  GetInvestorStandardizationStandardization as StandardizationRecord,
)
from ..graphql.generated.list_investor_frameworks import (
  ListInvestorFrameworks,
)
from ..graphql.generated.list_investor_frameworks import (
  ListInvestorFrameworksFrameworks as FrameworkList,
)
from ..graphql.generated.list_investor_report_mappings import (
  ListInvestorReportMappings,
)
from ..graphql.generated.list_investor_report_mappings import (
  ListInvestorReportMappingsReportMappings as ReportMappingList,
)
from ..graphql.generated.get_investor_holdings import (
  GetInvestorHoldings,
)
from ..graphql.generated.get_investor_holdings import (
  GetInvestorHoldingsHoldings as InvestorHoldings,
)
from ..graphql.generated.get_investor_portfolio_block import (
  GetInvestorPortfolioBlock,
)
from ..graphql.generated.get_investor_portfolio_block import (
  GetInvestorPortfolioBlockPortfolioBlock as PortfolioBlock,
)
from ..graphql.generated.get_investor_position import (
  GetInvestorPosition,
)
from ..graphql.generated.get_investor_position import (
  GetInvestorPositionPosition as InvestorPosition,
)
from ..graphql.generated.get_investor_security import (
  GetInvestorSecurity,
)
from ..graphql.generated.get_investor_security import (
  GetInvestorSecuritySecurity as InvestorSecurity,
)
from ..graphql.generated.list_investor_portfolios import (
  ListInvestorPortfolios,
)
from ..graphql.generated.list_investor_portfolios import (
  ListInvestorPortfoliosPortfolios as PortfoliosPage,
)
from ..graphql.generated.list_investor_positions import (
  ListInvestorPositions,
)
from ..graphql.generated.list_investor_positions import (
  ListInvestorPositionsPositions as PositionsPage,
)
from ..graphql.generated.list_investor_securities import (
  ListInvestorSecurities,
)
from ..graphql.generated.list_investor_securities import (
  ListInvestorSecuritiesSecurities as SecuritiesPage,
)
from ..graphql.generated.operations import (
  GET_INVESTOR_ADJUSTED_REPORT_GQL,
  GET_INVESTOR_CHECK_DISPOSITIONS_GQL,
  GET_INVESTOR_REPORT_MAPPING_GQL,
  GET_INVESTOR_STANDARDIZATION_GQL,
  LIST_INVESTOR_FRAMEWORKS_GQL,
  LIST_INVESTOR_REPORT_MAPPINGS_GQL,
  GET_INVESTOR_HOLDINGS_GQL,
  GET_INVESTOR_PORTFOLIO_BLOCK_GQL,
  GET_INVESTOR_POSITION_GQL,
  GET_INVESTOR_SECURITY_GQL,
  LIST_INVESTOR_PORTFOLIOS_GQL,
  LIST_INVESTOR_POSITIONS_GQL,
  LIST_INVESTOR_SECURITIES_GQL,
)
from ..models.adjust_report_request import AdjustReportRequest
from ..models.adjust_report_response import AdjustReportResponse
from ..models.create_report_upload_request import CreateReportUploadRequest
from ..models.create_report_upload_response import CreateReportUploadResponse
from ..models.dispose_check_request import DisposeCheckRequest
from ..models.dispose_check_response import DisposeCheckResponse
from ..models.preview_report_mapping_request import PreviewReportMappingRequest
from ..models.preview_report_mapping_response import PreviewReportMappingResponse
from ..models.report_mapping_response import ReportMappingResponse
from ..models.review_report_mapping_request import ReviewReportMappingRequest
from ..models.review_report_mapping_response import ReviewReportMappingResponse
from ..models.set_report_mapping_request import SetReportMappingRequest
from ..models.standardize_report_request import StandardizeReportRequest
from ..models.standardize_report_response import StandardizeReportResponse
from ..models.create_issuer_request import CreateIssuerRequest
from ..models.create_portfolio_block_request import CreatePortfolioBlockRequest
from ..models.create_security_request import CreateSecurityRequest
from ..models.delete_portfolio_block_operation import DeletePortfolioBlockOperation
from ..models.delete_portfolio_block_response import DeletePortfolioBlockResponse
from ..models.delete_result import DeleteResult
from ..models.delete_security_operation import DeleteSecurityOperation
from ..models.ingest_report_request import IngestReportRequest
from ..models.ingest_report_response import IngestReportResponse
from ..models.issuer_response import IssuerResponse
from ..models.portfolio_block_envelope import PortfolioBlockEnvelope
from ..models.security_response import SecurityResponse
from ..models.update_portfolio_block_operation import UpdatePortfolioBlockOperation
from ..models.update_security_operation import UpdateSecurityOperation


class InvestorClient:
  """High-level facade for the RoboInvestor domain."""

  def __init__(self, config: dict[str, Any]):
    self.config = config
    self.base_url = config["base_url"]
    self.headers = config.get("headers", {})
    self.token = config.get("token")
    self.timeout = config.get("timeout", 60)

  def _get_client(self) -> AuthenticatedClient:
    # Resolved per call: a configured `token_provider` wins over the
    # static token, so rotating credentials are picked up per-request.
    token = resolve_config_token(self.config)
    if not token:
      raise RuntimeError("No API key provided. Set X-API-Key in headers.")
    return retrying_authenticated_client(
      base_url=self.base_url,
      token=token,
      headers=self.headers,
      config=self.config,
    )

  def _get_graphql_client(self) -> GraphQLClient:
    token = resolve_config_token(self.config)
    if not token:
      raise RuntimeError("No API key provided. Set X-API-Key in headers.")
    return GraphQLClient(
      base_url=self.base_url,
      token=token,
      headers=self.headers,
      timeout=self.timeout,
      max_retries=self.config.get("max_retries", DEFAULT_MAX_RETRIES),
      retry_delay_ms=self.config.get("retry_delay", DEFAULT_RETRY_DELAY_MS),
    )

  def _query(
    self,
    graph_id: str,
    query: str,
    variables: dict[str, Any] | None = None,
  ) -> dict[str, Any]:
    """Execute a read against the per-graph GraphQL endpoint.

    ``None`` values in ``variables`` are stripped before sending — see
    the ``LedgerClient._query`` docstring for the rationale.
    """
    cleaned = strip_none_vars(variables) if variables else None
    return self._get_graphql_client().execute(graph_id, query, cleaned)

  # The backend's `OperationEnvelope` is generic on the result type
  # (`OperationEnvelope[T]`). Each typed op generates a separate
  # `OperationEnvelope<ResultType>` attrs class in the SDK, with no
  # shared base — so an `isinstance(envelope, OperationEnvelope)` check
  # would reject typed ops like `create-portfolio-block`. We duck-type
  # on the four envelope fields instead, which keeps the helper working
  # for every current and future typed op without import bookkeeping.
  _ENVELOPE_FIELDS = ("operation", "operation_id", "status", "result")

  def _is_envelope(self, value: Any) -> bool:
    return all(hasattr(value, f) for f in self._ENVELOPE_FIELDS)

  def _call_op(self, label: str, response: Any) -> Any:
    """Common error handling for every generated op_* REST call.

    Returns the parsed envelope unchanged. Typed-envelope ops surface
    ``envelope.result`` as the SDK's typed attrs class (e.g.
    ``PortfolioBlockEnvelope``); untyped ops surface it as a plain dict.
    Facade methods are responsible for casting the result to the type
    they advertise.
    """
    if response.status_code not in (HTTPStatus.OK, HTTPStatus.ACCEPTED):
      raise RuntimeError(
        f"{label} failed: {response.status_code}: {response.content!r}"
      )
    envelope = response.parsed
    if not self._is_envelope(envelope):
      raise RuntimeError(f"{label} failed: unexpected response shape: {envelope!r}")
    return envelope

  def _typed_result(
    self,
    label: str,
    envelope: Any,
    expected: type[Any],
    *,
    sentinel_on_empty: bool = False,
  ) -> Any:
    """Return ``envelope.result`` for typed-envelope facade methods.

    See :meth:`LedgerClient._typed_result` for the contract. Briefly: in
    production the SDK gives back the typed attrs class; in tests using
    dict mocks the result is a plain dict. ``None``/``Unset`` raises unless
    ``sentinel_on_empty`` is set, which delete-style ops pass to preserve
    their historical ``{"deleted": True}`` return.
    """
    result = envelope.result
    if result is None or (
      hasattr(result, "__class__") and "Unset" in result.__class__.__name__
    ):
      if sentinel_on_empty:
        return {"deleted": True}
      raise RuntimeError(f"{label}: operation envelope had no result")
    return result

  # ── Portfolios ──────────────────────────────────────────────────────

  def list_portfolios(
    self, graph_id: str, limit: int = 100, offset: int = 0
  ) -> PortfoliosPage | None:
    """List portfolios with pagination."""
    data = self._query(
      graph_id, LIST_INVESTOR_PORTFOLIOS_GQL, {"limit": limit, "offset": offset}
    )
    return ListInvestorPortfolios.model_validate(data).portfolios

  def get_portfolio_block(
    self, graph_id: str, portfolio_id: str
  ) -> PortfolioBlock | None:
    """Get the portfolio block: the portfolio with its active positions, their
    securities and issuing entities (disposed positions are left out; list
    them with ``list_positions(status="disposed")``). Returns None if not
    found."""
    data = self._query(
      graph_id, GET_INVESTOR_PORTFOLIO_BLOCK_GQL, {"portfolioId": portfolio_id}
    )
    return GetInvestorPortfolioBlock.model_validate(data).portfolio_block

  def create_portfolio_block(
    self, graph_id: str, body: dict[str, Any]
  ) -> PortfolioBlockEnvelope:
    """Create a portfolio with optional initial positions in one atomic operation."""
    request = CreatePortfolioBlockRequest.from_dict(body)
    response = op_create_portfolio_block(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Create portfolio block", response)
    return self._typed_result(
      "Create portfolio block", envelope, PortfolioBlockEnvelope
    )

  def update_portfolio_block(
    self,
    graph_id: str,
    portfolio_id: str,
    updates: dict[str, Any],
  ) -> PortfolioBlockEnvelope:
    """Update portfolio metadata and/or apply position deltas (add/update/dispose)."""
    body_dict = {**updates, "portfolio_id": portfolio_id}
    body = UpdatePortfolioBlockOperation.from_dict(body_dict)
    response = op_update_portfolio_block(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Update portfolio block", response)
    return self._typed_result(
      "Update portfolio block", envelope, PortfolioBlockEnvelope
    )

  def delete_portfolio_block(
    self,
    graph_id: str,
    portfolio_id: str,
    confirm_active_positions: bool = False,
  ) -> DeletePortfolioBlockResponse:
    """Delete a portfolio and all its positions. Requires `confirm_active_positions=True` when active positions exist."""
    body = DeletePortfolioBlockOperation(
      portfolio_id=portfolio_id,
      confirm_active_positions=confirm_active_positions,
    )
    response = op_delete_portfolio_block(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Delete portfolio block", response)
    return self._typed_result(
      "Delete portfolio block",
      envelope,
      DeletePortfolioBlockResponse,
      sentinel_on_empty=True,
    )

  # ── Securities ──────────────────────────────────────────────────────

  def list_securities(
    self,
    graph_id: str,
    entity_id: str | None = None,
    security_type: str | None = None,
    is_active: bool | None = None,
    limit: int = 100,
    offset: int = 0,
  ) -> SecuritiesPage | None:
    """List securities with pagination and filters."""
    data = self._query(
      graph_id,
      LIST_INVESTOR_SECURITIES_GQL,
      {
        "entityId": entity_id,
        "securityType": security_type,
        "isActive": is_active,
        "limit": limit,
        "offset": offset,
      },
    )
    return ListInvestorSecurities.model_validate(data).securities

  def get_security(self, graph_id: str, security_id: str) -> InvestorSecurity | None:
    """Get a single security by id. Returns None if it doesn't exist."""
    data = self._query(graph_id, GET_INVESTOR_SECURITY_GQL, {"securityId": security_id})
    return GetInvestorSecurity.model_validate(data).security

  def create_security(self, graph_id: str, body: dict[str, Any]) -> SecurityResponse:
    """Create a new security in this graph's registry. Its ``entity_id`` is
    the issuer, not the holder. Without ``entity_id``, ``source_graph_id``
    links it to the entity already linked from the issuer's graph, or, when
    there is none yet, once a report from that graph arrives."""
    request = CreateSecurityRequest.from_dict(body)
    response = op_create_security(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Create security", response)
    return self._typed_result("Create security", envelope, SecurityResponse)

  # ── Issuers and received reports ────────────────────────────────────

  def create_issuer(self, graph_id: str, body: dict[str, Any]) -> IssuerResponse:
    """Add a company the fund holds or follows that keeps its books
    elsewhere. The issuer is an entity in this graph: pass its ``id`` to
    ``create_security`` as ``entity_id`` and to ``ingest_report``."""
    request = CreateIssuerRequest.from_dict(body)
    response = op_create_issuer(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Create issuer", response)
    return self._typed_result("Create issuer", envelope, IssuerResponse)

  def ingest_report(self, graph_id: str, body: dict[str, Any]) -> IngestReportResponse:
    """Load a report a company sent onto its entity. ``body`` names the
    ``entity_id`` and gives the report as exactly one of ``holon``, ``tavi``,
    ``report`` (rows read from a PDF or a workbook), ``upload_id`` (a file
    sent with ``create_report_upload``) or ``filing`` (a published filing
    named by ticker, with an optional fiscal year or accession). Set
    ``dry_run`` to check it and write nothing. A report that does not check
    is refused with each reason."""
    request = IngestReportRequest.from_dict(body)
    response = op_ingest_report(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Ingest report", response)
    return self._typed_result("Ingest report", envelope, IngestReportResponse)

  def create_report_upload(
    self, graph_id: str, body: dict[str, Any]
  ) -> CreateReportUploadResponse:
    """Get an address to send a report file to, for a holon or Tavi file too
    large to pass as text. ``body`` gives the ``file_name`` (``.holon.jsonld``,
    ``.jsonld`` or ``.tavi.json``, optionally gzipped). PUT the file to the
    returned address, then pass the returned ``upload_id`` to
    ``ingest_report``. An upload that is never loaded expires."""
    request = CreateReportUploadRequest.from_dict(body)
    response = op_create_report_upload(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Create report upload", response)
    return self._typed_result(
      "Create report upload", envelope, CreateReportUploadResponse
    )

  # ── Standardization: a received report in the fund's own framework ───
  #
  # The framework itself is a taxonomy block of type ``custom_ontology``,
  # created with the ``create_taxonomy_block`` operation on this graph.

  def set_report_mapping(
    self, graph_id: str, body: dict[str, Any]
  ) -> ReportMappingResponse:
    """Store how one company's reported lines fill a framework's lines.
    ``body`` names the ``entity_id``, the ``target_taxonomy_id`` and the
    ``rules``; a total is computed by the framework and can only be tied
    (``ties``) to the one the company reported. One mapping per company and
    framework: storing it again makes a new version, which is a draft until
    a person reviews it. For a framework that is a reporting style, code
    places the report's lines and ``body`` carries ``fixes`` in place of
    ``rules``: the lines to read otherwise than code reads them."""
    request = SetReportMappingRequest.from_dict(body)
    response = op_set_report_mapping(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Set report mapping", response)
    return self._typed_result("Set report mapping", envelope, ReportMappingResponse)

  def preview_report_mapping(
    self, graph_id: str, body: dict[str, Any]
  ) -> PreviewReportMappingResponse:
    """Read a mapping as a reviewer needs it and store nothing: each
    framework line with the reported lines that fill it and, given a
    ``report_id``, each value in every period the report states with the
    checks of a dry run."""
    request = PreviewReportMappingRequest.from_dict(body)
    response = op_preview_report_mapping(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Preview report mapping", response)
    return self._typed_result(
      "Preview report mapping", envelope, PreviewReportMappingResponse
    )

  def review_report_mapping(
    self, graph_id: str, body: dict[str, Any]
  ) -> ReviewReportMappingResponse:
    """Record that a person has read a mapping (``status`` ``reviewed``,
    with who and when), or take it back to ``draft``."""
    request = ReviewReportMappingRequest.from_dict(body)
    response = op_review_report_mapping(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Review report mapping", response)
    return self._typed_result(
      "Review report mapping", envelope, ReviewReportMappingResponse
    )

  def standardize_report(
    self, graph_id: str, body: dict[str, Any]
  ) -> StandardizeReportResponse:
    """Project a received report (``report_id``) through a mapping
    (``mapping_id``) into the framework. Returns the lines, the checks, what
    the mapping left out and the framework's metrics. A result that passes
    is stored as a second report on the company in the framework's names;
    ``dry_run`` stores nothing, and a failing result is stored only with
    ``store_with_failures``. ``all_periods`` also standardizes each earlier
    period the report states."""
    request = StandardizeReportRequest.from_dict(body)
    response = op_standardize_report(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Standardize report", response)
    return self._typed_result("Standardize report", envelope, StandardizeReportResponse)

  def adjust_report(self, graph_id: str, body: dict[str, Any]) -> AdjustReportResponse:
    """Record an analyst's adjustment on one line of a standardized report
    (``element``, ``amount``, ``reason``), replace or withdraw one, or accept
    one that was proposed. Returns the register, each line and total moved
    and each metric reported and adjusted. What was reported is never
    changed. With only a ``report_id`` it reads what stands and writes
    nothing; ``get_adjusted_report`` is the same read."""
    request = AdjustReportRequest.from_dict(body)
    response = op_adjust_report(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Adjust report", response)
    return self._typed_result("Adjust report", envelope, AdjustReportResponse)

  def dispose_check(self, graph_id: str, body: dict[str, Any]) -> DisposeCheckResponse:
    """Record a category and reason on a total of a received report that
    does not foot, or accept one that was proposed. The check still fails;
    the disposition says why that is understood. With only a ``report_id`` it
    reads what stands and writes nothing; ``get_check_dispositions`` is the
    same read."""
    request = DisposeCheckRequest.from_dict(body)
    response = op_dispose_check(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Dispose check", response)
    return self._typed_result("Dispose check", envelope, DisposeCheckResponse)

  def list_frameworks(self, graph_id: str) -> FrameworkList | None:
    """The graph's own frameworks, each with its statements, metric blocks
    and how many companies are mapped into it."""
    data = self._query(graph_id, LIST_INVESTOR_FRAMEWORKS_GQL)
    return ListInvestorFrameworks.model_validate(data).frameworks

  def list_report_mappings(
    self,
    graph_id: str,
    entity_id: str | None = None,
    taxonomy_id: str | None = None,
  ) -> ReportMappingList | None:
    """Each company's mapping into a framework, without its rules. Filter
    by company or by framework."""
    data = self._query(
      graph_id,
      LIST_INVESTOR_REPORT_MAPPINGS_GQL,
      {"entityId": entity_id, "taxonomyId": taxonomy_id},
    )
    return ListInvestorReportMappings.model_validate(data).report_mappings

  def get_report_mapping(
    self,
    graph_id: str,
    mapping_id: str,
    report_id: str | None = None,
    face_sections: list[str] | None = None,
  ) -> ReportMapping | None:
    """One mapping with its rules. With ``report_id``, a received report of
    the same company, each line carries its value in every period and
    ``by_period`` gives the checks of a dry run. ``face_sections`` names that
    report's primary statements when its sections do not say which they
    are. Returns None if the mapping does not exist."""
    data = self._query(
      graph_id,
      GET_INVESTOR_REPORT_MAPPING_GQL,
      {
        "mappingId": mapping_id,
        "reportId": report_id,
        "faceSections": face_sections,
      },
    )
    return GetInvestorReportMapping.model_validate(data).report_mapping

  def get_standardization(
    self, graph_id: str, report_id: str
  ) -> StandardizationRecord | None:
    """How a standardized report was made: its source report, mapping and
    version, framework, checks and what was left out. None for a report that
    was not made by standardization."""
    data = self._query(
      graph_id, GET_INVESTOR_STANDARDIZATION_GQL, {"reportId": report_id}
    )
    return GetInvestorStandardization.model_validate(data).standardization

  def get_adjusted_report(
    self, graph_id: str, report_id: str, period_end: str | None = None
  ) -> AdjustedReport | None:
    """A standardized report's adjustments for a period and what they move:
    the register, each line and total reported and adjusted, and each metric
    both ways. ``period_end`` is an ISO date; omitted, the report's own."""
    data = self._query(
      graph_id,
      GET_INVESTOR_ADJUSTED_REPORT_GQL,
      {"reportId": report_id, "periodEnd": period_end},
    )
    return GetInvestorAdjustedReport.model_validate(data).adjusted_report

  def get_check_dispositions(
    self, graph_id: str, report_id: str
  ) -> CheckDispositions | None:
    """A received report's totals that do not foot, with the disposition
    standing on each and whether it still holds."""
    data = self._query(
      graph_id, GET_INVESTOR_CHECK_DISPOSITIONS_GQL, {"reportId": report_id}
    )
    return GetInvestorCheckDispositions.model_validate(data).check_dispositions

  def update_security(
    self,
    graph_id: str,
    security_id: str,
    updates: dict[str, Any],
  ) -> SecurityResponse:
    """Update a security's metadata. Only provided fields are applied."""
    body_dict = {**updates, "security_id": security_id}
    body = UpdateSecurityOperation.from_dict(body_dict)
    response = op_update_security(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Update security", response)
    return self._typed_result("Update security", envelope, SecurityResponse)

  def delete_security(self, graph_id: str, security_id: str) -> DeleteResult:
    """Soft-delete a security (sets is_active=False)."""
    body = DeleteSecurityOperation(security_id=security_id)
    response = op_delete_security(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Delete security", response)
    return self._typed_result(
      "Delete security", envelope, DeleteResult, sentinel_on_empty=True
    )

  # ── Positions (read-only — writes go through portfolio block) ────────

  def list_positions(
    self,
    graph_id: str,
    portfolio_id: str | None = None,
    security_id: str | None = None,
    status: str | None = None,
    limit: int = 100,
    offset: int = 0,
  ) -> PositionsPage | None:
    """List positions with pagination and filters."""
    data = self._query(
      graph_id,
      LIST_INVESTOR_POSITIONS_GQL,
      {
        "portfolioId": portfolio_id,
        "securityId": security_id,
        "status": status,
        "limit": limit,
        "offset": offset,
      },
    )
    return ListInvestorPositions.model_validate(data).positions

  def get_position(self, graph_id: str, position_id: str) -> InvestorPosition | None:
    """Get a single position by id. Returns None if it doesn't exist."""
    data = self._query(graph_id, GET_INVESTOR_POSITION_GQL, {"positionId": position_id})
    return GetInvestorPosition.model_validate(data).position

  # ── Holdings (aggregation) ─────────────────────────────────────────

  def get_holdings(self, graph_id: str, portfolio_id: str) -> InvestorHoldings | None:
    """One portfolio's active positions, grouped by issuing entity."""
    data = self._query(
      graph_id, GET_INVESTOR_HOLDINGS_GQL, {"portfolioId": portfolio_id}
    )
    return GetInvestorHoldings.model_validate(data).holdings
