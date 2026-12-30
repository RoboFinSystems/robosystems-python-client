"""Ledger Client for RoboSystems API.

High-level facade for everything the RoboLedger domain exposes: entity,
chart of accounts, transactions, taxonomy + mappings, fiscal calendar,
schedules, and period close.

**Transport split:**
- **Reads** go through GraphQL at `/extensions/{graph_id}/graphql`
  (via the local `GraphQLClient` wrapping httpx). The graph is in the
  URL, not in the query.
- **Writes** go through named command operations at
  `/extensions/roboledger/{graph_id}/operations/{operation_name}`
  (via the OpenAPI-generated functions in the
  `robosystems_client/api/robo_ledger_*/` packages, one per stage of
  the ledger: setup, taxonomy, information blocks, ledger events,
  fiscal close, reports, distribution, analytical views). Each command
  returns an `OperationEnvelope`; the facade unwraps
  `envelope.result` and returns the operation's result. The one async
  dispatch, `auto_map_elements`, returns a small ack dict with the
  operation id instead; every other write, `create_report` included,
  completes before it returns.

Reports, statements, and publish lists are included on this client —
same backend surface as the ledger operations.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from http import HTTPStatus
from pathlib import Path
from typing import Any, Literal, cast

import httpx

from ..api.robo_ledger_taxonomy_mapping.auto_map_elements import (
  sync_detailed as op_auto_map_elements,
)
from ..api.robo_ledger_analytical_views.build_fact_grid import (
  sync_detailed as op_build_fact_grid,
)
from ..api.robo_ledger_fiscal_close.close_period import (
  sync_detailed as op_close_period,
)
from ..api.robo_ledger_fiscal_close.promote_obligations import (
  sync_detailed as op_promote_obligations,
)
from ..api.robo_ledger_ledger_events.preview_reconciling_item import (
  sync_detailed as op_preview_reconciling_item,
)
from ..api.robo_ledger_ledger_events.resolve_reconciling_item import (
  sync_detailed as op_resolve_reconciling_item,
)
from ..api.robo_ledger_ledger_events.preview_reconciliations import (
  sync_detailed as op_preview_reconciliations,
)
from ..api.robo_ledger_ledger_events.propose_consolidation_entries import (
  sync_detailed as op_propose_consolidation_entries,
)
from ..api.robo_ledger_ledger_events.record_opening_balance import (
  sync_detailed as op_record_opening_balance,
)
from ..api.robo_ledger_ledger_events.set_allocation_override import (
  sync_detailed as op_set_allocation_override,
)
from ..api.robo_ledger_ledger_events.record_acquisition import (
  sync_detailed as op_record_acquisition,
)
from ..api.robo_ledger_ledger_events.record_ownership_change import (
  sync_detailed as op_record_ownership_change,
)
from ..api.robo_ledger_ledger_events.record_deconsolidation import (
  sync_detailed as op_record_deconsolidation,
)
from ..api.robo_ledger_ledger_events.record_statement_balance import (
  sync_detailed as op_record_statement_balance,
)
from ..api.robo_ledger_ledger_events.refresh_reconciliations import (
  sync_detailed as op_refresh_reconciliations,
)
from ..api.robo_ledger_ledger_events.set_reconciliation_policy import (
  sync_detailed as op_set_reconciliation_policy,
)
from ..api.robo_ledger_ledger_events.sign_off_reconciliation import (
  sync_detailed as op_sign_off_reconciliation,
)
from ..api.robo_ledger_information_blocks.compute_metrics import (
  sync_detailed as op_compute_metrics,
)
from ..api.robo_ledger_ledger_events.create_agent import (
  sync_detailed as op_create_agent,
)
from ..api.robo_ledger_ledger_events.create_dimension import (
  sync_detailed as op_create_dimension,
)
from ..api.robo_ledger_ledger_events.create_event_block import (
  sync_detailed as op_create_event_block,
)
from ..api.robo_ledger_ledger_events.create_event_handler import (
  sync_detailed as op_create_event_handler,
)
from ..api.robo_ledger_analytical_views.financial_statement_analysis import (
  sync_detailed as op_financial_statement_analysis,
)
from ..api.robo_ledger_analytical_views.consolidation_worksheet import (
  sync_detailed as op_consolidation_worksheet,
)
from ..api.robo_ledger_analytical_views.preview_consolidation_entries import (
  sync_detailed as op_preview_consolidation_entries,
)
from ..api.robo_ledger_analytical_views.live_financial_statement import (
  sync_detailed as op_live_financial_statement,
)
from ..api.robo_ledger_ledger_events.preview_event_block import (
  sync_detailed as op_preview_event_block,
)
from ..api.robo_ledger_ledger_events.learn_classification_defaults import (
  sync_detailed as op_learn_classification_defaults,
)
from ..api.robo_ledger_ledger_events.accept_suggestions import (
  sync_detailed as op_accept_suggestions,
)
from ..api.robo_ledger_ledger_events.update_agent import (
  sync_detailed as op_update_agent,
)
from ..api.robo_ledger_ledger_events.update_dimension import (
  sync_detailed as op_update_dimension,
)
from ..api.robo_ledger_ledger_events.update_event_block import (
  sync_detailed as op_update_event_block,
)
from ..api.robo_ledger_ledger_events.update_event_handler import (
  sync_detailed as op_update_event_handler,
)
from ..api.robo_ledger_taxonomy_mapping.create_mapping_association import (
  sync_detailed as op_create_mapping_association,
)
from ..api.robo_ledger_information_blocks.create_information_block import (
  sync_detailed as op_create_information_block,
)
from ..api.robo_ledger_taxonomy_mapping.delete_mapping_association import (
  sync_detailed as op_delete_mapping_association,
)
from ..api.robo_ledger_taxonomy_mapping.confirm_mapping_association import (
  sync_detailed as op_confirm_mapping_association,
)
from ..api.robo_ledger_setup.initialize_chart_of_accounts import (
  sync_detailed as op_initialize_chart_of_accounts,
)
from ..api.robo_ledger_setup.initialize_ledger import (
  sync_detailed as op_initialize_ledger,
)
from ..api.robo_ledger_fiscal_close.reopen_period import (
  sync_detailed as op_reopen_period,
)
from ..api.robo_ledger_fiscal_close.set_close_target import (
  sync_detailed as op_set_close_target,
)
from ..api.robo_ledger_setup.change_calendar_start import (
  sync_detailed as op_change_calendar_start,
)
from ..api.robo_ledger_taxonomy_mapping.create_taxonomy_block import (
  sync_detailed as op_create_taxonomy_block,
)
from ..api.robo_ledger_taxonomy_mapping.update_taxonomy_block import (
  sync_detailed as op_update_taxonomy_block,
)
from ..api.robo_ledger_taxonomy_mapping.delete_taxonomy_block import (
  sync_detailed as op_delete_taxonomy_block,
)
from ..api.robo_ledger_information_blocks.bind_text_block import (
  sync_detailed as op_bind_text_block,
)
from ..api.robo_ledger_information_blocks.evaluate_rules import (
  sync_detailed as op_evaluate_rules,
)
from ..api.robo_ledger_setup.create_entity import (
  sync_detailed as op_create_entity,
)
from ..api.robo_ledger_setup.link_bank_account import (
  sync_detailed as op_link_bank_account,
)
from ..api.robo_ledger_setup.update_entity import (
  sync_detailed as op_update_entity,
)
from ..api.robo_ledger_information_blocks.update_information_block import (
  sync_detailed as op_update_information_block,
)
from ..api.robo_ledger_fiscal_close.rebuild_schedule import (
  sync_detailed as op_rebuild_schedule,
)
from ..api.robo_ledger_fiscal_close.preview_schedule import (
  sync_detailed as op_preview_schedule,
)
from ..api.robo_ledger_report_distribution.add_publish_list_members import (
  sync_detailed as op_add_publish_list_members,
)
from ..api.robo_ledger_report_distribution.block_source_graph import (
  sync_detailed as op_block_source_graph,
)
from ..api.robo_ledger_report_distribution.create_publish_list import (
  sync_detailed as op_create_publish_list,
)
from ..api.robo_ledger_reports.create_report import (
  sync_detailed as op_create_report,
)
from ..api.robo_ledger_report_distribution.delete_publish_list import (
  sync_detailed as op_delete_publish_list,
)
from ..api.robo_ledger_reports.delete_report import (
  sync_detailed as op_delete_report,
)
from ..api.robo_ledger_reports.file_report import (
  sync_detailed as op_file_report,
)
from ..api.robo_ledger_reports.regenerate_report import (
  sync_detailed as op_regenerate_report,
)
from ..api.robo_ledger_report_distribution.remove_publish_list_member import (
  sync_detailed as op_remove_publish_list_member,
)
from ..api.robo_ledger_report_distribution.revoke_report_share import (
  sync_detailed as op_revoke_report_share,
)
from ..api.robo_ledger_report_distribution.share_report import (
  sync_detailed as op_share_report,
)
from ..api.robo_ledger_reports.transition_filing_status import (
  sync_detailed as op_transition_filing_status,
)
from ..api.robo_ledger_report_distribution.unblock_source_graph import (
  sync_detailed as op_unblock_source_graph,
)
from ..api.robo_ledger_report_distribution.update_publish_list import (
  sync_detailed as op_update_publish_list,
)
from ..api.robo_ledger_taxonomy_mapping.link_entity_taxonomy import (
  sync_detailed as op_link_entity_taxonomy,
)
from ..api.robo_ledger_ledger_events.delete_journal_entry import (
  sync_detailed as op_delete_journal_entry,
)
from ..api.robo_ledger_information_blocks.delete_information_block import (
  sync_detailed as op_delete_information_block,
)
from ..api.robo_ledger_ledger_events.update_journal_entry import (
  sync_detailed as op_update_journal_entry,
)
from ..client import AuthenticatedClient
from .retry import (
  DEFAULT_MAX_RETRIES,
  DEFAULT_RETRY_DELAY_MS,
  retrying_authenticated_client,
)
from ..graphql.client import GraphQLClient, strip_none_vars
from .token_utils import resolve_config_token
from ..graphql.generated.get_information_block import (
  GetInformationBlock,
)
from ..graphql.generated.get_information_block import (
  GetInformationBlockInformationBlock as InformationBlock,
)
from ..graphql.generated.get_ledger_account_rollups import (
  GetLedgerAccountRollups,
)
from ..graphql.generated.get_ledger_account_rollups import (
  GetLedgerAccountRollupsAccountRollups as LedgerAccountRollups,
)
from ..graphql.generated.get_ledger_account_tree import (
  GetLedgerAccountTree,
)
from ..graphql.generated.get_ledger_account_tree import (
  GetLedgerAccountTreeAccountTree as LedgerAccountTree,
)
from ..graphql.generated.list_ledger_bank_accounts import (
  ListLedgerBankAccounts,
)
from ..graphql.generated.list_ledger_bank_accounts import (
  ListLedgerBankAccountsBankAccounts as LedgerBankAccountList,
)
from ..graphql.generated.get_ledger_agent import (
  GetLedgerAgent,
)
from ..graphql.generated.get_ledger_agent import (
  GetLedgerAgentAgent as LedgerAgent,
)
from ..graphql.generated.get_ledger_closing_book_structures import (
  GetLedgerClosingBookStructures,
)
from ..graphql.generated.get_ledger_closing_book_structures import (
  GetLedgerClosingBookStructuresClosingBookStructures as ClosingBookStructures,
)
from ..graphql.generated.get_ledger_entity import (
  GetLedgerEntity,
)
from ..graphql.generated.get_ledger_entity import (
  GetLedgerEntityEntity as LedgerEntity,
)
from ..graphql.generated.get_ledger_event_block import (
  GetLedgerEventBlock,
)
from ..graphql.generated.get_ledger_event_block import (
  GetLedgerEventBlockEventBlock as LedgerEventBlock,
)
from ..graphql.generated.get_ledger_fiscal_calendar import (
  GetLedgerFiscalCalendar,
)
from ..graphql.generated.get_ledger_fiscal_calendar import (
  GetLedgerFiscalCalendarFiscalCalendar as FiscalCalendar,
)
from ..graphql.generated.list_ledger_reconciliations import (
  ListLedgerReconciliations,
)
from ..graphql.generated.list_ledger_reconciliations import (
  ListLedgerReconciliationsReconciliations as ReconciliationList,
)
from ..graphql.generated.list_chart_templates import (
  ListChartTemplates,
)
from ..graphql.generated.list_industries import (
  ListIndustries,
)
from ..graphql.generated.list_industries import (
  ListIndustriesIndustries as Industry,
)
from ..graphql.generated.list_chart_templates import (
  ListChartTemplatesChartTemplates as ChartTemplate,
)
from ..graphql.generated.get_ledger_mapped_trial_balance import (
  GetLedgerMappedTrialBalance,
)
from ..graphql.generated.get_ledger_mapped_trial_balance import (
  GetLedgerMappedTrialBalanceMappedTrialBalance as MappedTrialBalance,
)
from ..graphql.generated.get_ledger_mapping import (
  GetLedgerMapping,
)
from ..graphql.generated.get_ledger_mapping import (
  GetLedgerMappingMapping as LedgerMapping,
)
from ..graphql.generated.get_ledger_mapping_coverage import (
  GetLedgerMappingCoverage,
)
from ..graphql.generated.get_ledger_mapping_coverage import (
  GetLedgerMappingCoverageMappingCoverage as MappingCoverage,
)
from ..graphql.generated.get_ledger_period_close_status import (
  GetLedgerPeriodCloseStatus,
)
from ..graphql.generated.get_ledger_period_close_status import (
  GetLedgerPeriodCloseStatusPeriodCloseStatus as PeriodCloseStatus,
)
from ..graphql.generated.get_ledger_period_drafts import (
  GetLedgerPeriodDrafts,
)
from ..graphql.generated.get_ledger_period_drafts import (
  GetLedgerPeriodDraftsPeriodDrafts as PeriodDrafts,
)
from ..graphql.generated.get_ledger_publish_list import (
  GetLedgerPublishList,
)
from ..graphql.generated.get_ledger_publish_list import (
  GetLedgerPublishListPublishList as PublishList,
)
from ..graphql.generated.get_ledger_report import (
  GetLedgerReport,
)
from ..graphql.generated.get_ledger_report import (
  GetLedgerReportReport as LedgerReport,
)
from ..graphql.generated.get_ledger_report_download_url import (
  GetLedgerReportDownloadUrl,
)
from ..graphql.generated.get_ledger_report_package import (
  GetLedgerReportPackage,
)
from ..graphql.generated.get_ledger_report_package import (
  GetLedgerReportPackageReportPackage as ReportPackage,
)
from ..graphql.generated.get_ledger_reporting_taxonomy import (
  GetLedgerReportingTaxonomy,
)
from ..graphql.generated.get_ledger_reporting_taxonomy import (
  GetLedgerReportingTaxonomyReportingTaxonomy as ReportingTaxonomy,
)
from ..graphql.generated.get_ledger_statement import (
  GetLedgerStatement,
)
from ..graphql.generated.get_ledger_statement import (
  GetLedgerStatementStatement as LedgerStatement,
)
from ..graphql.generated.get_ledger_summary import (
  GetLedgerSummary,
)
from ..graphql.generated.get_ledger_summary import (
  GetLedgerSummarySummary as LedgerSummary,
)
from ..graphql.generated.get_ledger_transaction import (
  GetLedgerTransaction,
)
from ..graphql.generated.get_ledger_transaction import (
  GetLedgerTransactionTransaction as LedgerTransaction,
)
from ..graphql.generated.get_ledger_account_register import (
  GetLedgerAccountRegister,
)
from ..graphql.generated.get_ledger_account_register import (
  GetLedgerAccountRegisterAccountRegister as AccountRegister,
)
from ..graphql.generated.get_ledger_trial_balance import (
  GetLedgerTrialBalance,
)
from ..graphql.generated.get_ledger_trial_balance import (
  GetLedgerTrialBalanceTrialBalance as TrialBalance,
)
from ..graphql.generated.list_information_block_summaries import (
  ListInformationBlockSummaries,
  ListInformationBlockSummariesInformationBlockSummaries,
)
from ..graphql.generated.list_information_blocks import (
  ListInformationBlocks,
  ListInformationBlocksInformationBlocks,
)
from ..graphql.generated.list_ledger_accounts import (
  ListLedgerAccounts,
)
from ..graphql.generated.list_ledger_accounts import (
  ListLedgerAccountsAccounts as LedgerAccountsPage,
)
from ..graphql.generated.list_ledger_blocked_source_graphs import (
  ListLedgerBlockedSourceGraphs,
)
from ..graphql.generated.list_ledger_blocked_source_graphs import (
  ListLedgerBlockedSourceGraphsBlockedSourceGraphs as BlockedSourceGraphsPage,
)
from ..graphql.generated.list_ledger_event_handlers import (
  ListLedgerEventHandlers,
)
from ..graphql.generated.get_ledger_event_handler import GetLedgerEventHandler
from ..graphql.generated.get_ledger_event_handler import (
  GetLedgerEventHandlerEventHandler as EventHandler,
)
from ..graphql.generated.get_ledger_allocation_share import (
  GetLedgerAllocationShare,
)
from ..graphql.generated.get_ledger_allocation_share import (
  GetLedgerAllocationShareAllocationShare as AllocationShare,
)
from ..graphql.generated.list_ledger_allocation_overrides import (
  ListLedgerAllocationOverrides,
)
from ..graphql.generated.list_ledger_allocation_overrides import (
  ListLedgerAllocationOverridesAllocationOverridesOverrides as AllocationOverride,
)
from ..graphql.generated.list_ledger_event_handlers import (
  ListLedgerEventHandlersEventHandlers as EventHandlersPage,
)
from ..graphql.generated.list_ledger_report_shares import (
  ListLedgerReportShares,
)
from ..graphql.generated.list_ledger_report_shares import (
  ListLedgerReportSharesReportShares as ReportSharesPage,
)
from ..graphql.generated.list_ledger_agents import (
  ListLedgerAgents,
  ListLedgerAgentsAgents,
)
from ..graphql.generated.list_ledger_elements import (
  ListLedgerElements,
)
from ..graphql.generated.list_ledger_elements import (
  ListLedgerElementsElements as LedgerElementsPage,
)
from ..graphql.generated.list_ledger_entities import (
  ListLedgerEntities,
  ListLedgerEntitiesEntities,
)
from ..graphql.generated.list_ledger_event_blocks import (
  ListLedgerEventBlocks,
  ListLedgerEventBlocksEventBlocks,
)
from ..graphql.generated.list_ledger_mappings import (
  ListLedgerMappings,
  ListLedgerMappingsMappingsStructures,
)
from ..graphql.generated.list_ledger_publish_lists import (
  ListLedgerPublishLists,
)
from ..graphql.generated.list_ledger_publish_lists import (
  ListLedgerPublishListsPublishLists as PublishListsPage,
)
from ..graphql.generated.list_ledger_reports import (
  ListLedgerReports,
  ListLedgerReportsReportsReports,
)
from ..graphql.generated.list_ledger_journal_entries import (
  ListLedgerJournalEntries,
)
from ..graphql.generated.list_ledger_journal_entries import (
  ListLedgerJournalEntriesJournalEntries as LedgerJournalEntriesPage,
)
from ..graphql.generated.list_ledger_structures import (
  ListLedgerStructures,
  ListLedgerStructuresStructuresStructures,
)
from ..graphql.generated.list_ledger_taxonomies import (
  ListLedgerTaxonomies,
  ListLedgerTaxonomiesTaxonomiesTaxonomies,
)
from ..graphql.generated.list_ledger_transactions import (
  ListLedgerTransactions,
)
from ..graphql.generated.list_ledger_transactions import (
  ListLedgerTransactionsTransactions as LedgerTransactionsPage,
)
from ..graphql.generated.list_ledger_unmapped_elements import (
  ListLedgerUnmappedElements,
  ListLedgerUnmappedElementsUnmappedElements,
)
from ..graphql.generated.mapping_candidates import (
  MappingCandidates,
  MappingCandidatesMappingCandidates,
)
from ..graphql.generated.flow_candidates import (
  FlowCandidates,
  FlowCandidatesFlowCandidates,
)
from ..graphql.generated.classification_stats import (
  ClassificationStats,
  ClassificationStatsClassificationStats,
)
from ..graphql.generated.aged_payables import AgedPayables, AgedPayablesAgedPayables
from ..graphql.generated.aged_receivables import (
  AgedReceivables,
  AgedReceivablesAgedReceivables,
)
from ..graphql.generated.discharge_candidates import (
  DischargeCandidates,
  DischargeCandidatesDischargeCandidates,
)
from ..graphql.generated.list_ledger_dimensions import (
  ListLedgerDimensions,
  ListLedgerDimensionsDimensions,
)
from ..graphql.generated.open_items_for_agent import (
  OpenItemsForAgent,
  OpenItemsForAgentOpenItemsForAgent,
)
from ..graphql.generated.operations import (
  GET_INFORMATION_BLOCK_GQL,
  GET_LEDGER_ACCOUNT_REGISTER_GQL,
  GET_LEDGER_ACCOUNT_ROLLUPS_GQL,
  GET_LEDGER_ACCOUNT_TREE_GQL,
  GET_LEDGER_AGENT_GQL,
  LIST_LEDGER_BANK_ACCOUNTS_GQL,
  GET_LEDGER_CLOSING_BOOK_STRUCTURES_GQL,
  GET_LEDGER_ENTITY_GQL,
  GET_LEDGER_EVENT_BLOCK_GQL,
  GET_LEDGER_FISCAL_CALENDAR_GQL,
  LIST_CHART_TEMPLATES_GQL,
  LIST_INDUSTRIES_GQL,
  LIST_LEDGER_RECONCILIATIONS_GQL,
  GET_LEDGER_MAPPED_TRIAL_BALANCE_GQL,
  GET_LEDGER_MAPPING_COVERAGE_GQL,
  GET_LEDGER_MAPPING_GQL,
  GET_LEDGER_PERIOD_CLOSE_STATUS_GQL,
  GET_LEDGER_PERIOD_DRAFTS_GQL,
  GET_LEDGER_PUBLISH_LIST_GQL,
  GET_LEDGER_REPORT_DOWNLOAD_URL_GQL,
  GET_LEDGER_REPORT_GQL,
  GET_LEDGER_REPORT_PACKAGE_GQL,
  GET_LEDGER_REPORTING_TAXONOMY_GQL,
  GET_LEDGER_STATEMENT_GQL,
  GET_LEDGER_SUMMARY_GQL,
  GET_LEDGER_TRANSACTION_GQL,
  GET_LEDGER_TRIAL_BALANCE_GQL,
  LIST_INFORMATION_BLOCK_SUMMARIES_GQL,
  LIST_INFORMATION_BLOCKS_GQL,
  LIST_LEDGER_ACCOUNTS_GQL,
  LIST_LEDGER_BLOCKED_SOURCE_GRAPHS_GQL,
  LIST_LEDGER_REPORT_SHARES_GQL,
  LIST_LEDGER_EVENT_HANDLERS_GQL,
  GET_LEDGER_EVENT_HANDLER_GQL,
  GET_LEDGER_ALLOCATION_SHARE_GQL,
  LIST_LEDGER_ALLOCATION_OVERRIDES_GQL,
  LIST_LEDGER_AGENTS_GQL,
  LIST_LEDGER_DIMENSIONS_GQL,
  LIST_LEDGER_ELEMENTS_GQL,
  LIST_LEDGER_ENTITIES_GQL,
  LIST_LEDGER_EVENT_BLOCKS_GQL,
  LIST_LEDGER_JOURNAL_ENTRIES_GQL,
  LIST_LEDGER_MAPPINGS_GQL,
  LIST_LEDGER_PUBLISH_LISTS_GQL,
  LIST_LEDGER_REPORTS_GQL,
  LIST_LEDGER_STRUCTURES_GQL,
  LIST_LEDGER_TAXONOMIES_GQL,
  LIST_LEDGER_TRANSACTIONS_GQL,
  LIST_LEDGER_UNMAPPED_ELEMENTS_GQL,
  MAPPING_CANDIDATES_GQL,
  FLOW_CANDIDATES_GQL,
  CLASSIFICATION_STATS_GQL,
  AGED_RECEIVABLES_GQL,
  AGED_PAYABLES_GQL,
  OPEN_ITEMS_FOR_AGENT_GQL,
  DISCHARGE_CANDIDATES_GQL,
)
from ..models.add_publish_list_members_operation import AddPublishListMembersOperation
from ..models.auto_map_elements_operation import AutoMapElementsOperation
from ..models.create_agent_request import CreateAgentRequest
from ..models.create_dimension_request import CreateDimensionRequest
from ..models.dimension_response import DimensionResponse
from ..models.update_dimension_request import UpdateDimensionRequest
from ..models.create_entity_request import CreateEntityRequest
from ..models.link_bank_account_request import LinkBankAccountRequest
from ..models.link_bank_account_response import LinkBankAccountResponse
from ..models.create_event_block_request import CreateEventBlockRequest
from ..models.create_event_block_request_event_category import (
  CreateEventBlockRequestEventCategory,
)
from ..models.create_event_block_request_event_class import (
  CreateEventBlockRequestEventClass,
)
from ..models.create_event_block_request_metadata import (
  CreateEventBlockRequestMetadata,
)
from ..models.create_event_handler_request import CreateEventHandlerRequest
from ..models.financial_statement_analysis_request import (
  FinancialStatementAnalysisRequest,
)
from ..models.consolidation_worksheet_request import ConsolidationWorksheetRequest
from ..models.consolidation_worksheet_response import ConsolidationWorksheetResponse
from ..models.allocation_override_response import AllocationOverrideResponse
from ..models.preview_consolidation_entries_request import (
  PreviewConsolidationEntriesRequest,
)
from ..models.preview_consolidation_entries_response import (
  PreviewConsolidationEntriesResponse,
)
from ..models.propose_consolidation_entries_request import (
  ProposeConsolidationEntriesRequest,
)
from ..models.propose_consolidation_entries_response import (
  ProposeConsolidationEntriesResponse,
)
from ..models.set_allocation_override_request import SetAllocationOverrideRequest
from ..models.acquisition_allocation import AcquisitionAllocation
from ..models.acquisition_response import AcquisitionResponse
from ..models.record_acquisition_request import RecordAcquisitionRequest
from ..models.ownership_change_response import OwnershipChangeResponse
from ..models.record_ownership_change_request import RecordOwnershipChangeRequest
from ..models.deconsolidation_response import DeconsolidationResponse
from ..models.record_deconsolidation_request import RecordDeconsolidationRequest
from ..models.live_financial_statement_request import LiveFinancialStatementRequest
from ..models.financial_statement_analysis_response import (
  FinancialStatementAnalysisResponse,
)
from ..models.live_financial_statement_response import LiveFinancialStatementResponse
from ..models.view_response import ViewResponse
from ..models.update_agent_request import UpdateAgentRequest
from ..models.update_event_block_request import UpdateEventBlockRequest
from ..models.update_event_handler_request import UpdateEventHandlerRequest
from ..models.delete_journal_entry_request import DeleteJournalEntryRequest
from ..models.create_legacy_arm import CreateLegacyArm
from ..models.create_forecast_arm import CreateForecastArm
from ..models.delete_legacy_arm import DeleteLegacyArm
from ..models.delete_forecast_arm import DeleteForecastArm
from ..models.delete_schedule_arm import DeleteScheduleArm
from ..models.delete_schedule_request import DeleteScheduleRequest
from ..models.rebuild_schedule_request import RebuildScheduleRequest
from ..models.preview_schedule_request import PreviewScheduleRequest
from ..models.preview_schedule_response import PreviewScheduleResponse
from ..models.update_legacy_arm import UpdateLegacyArm
from ..models.update_forecast_arm import UpdateForecastArm
from ..models.link_entity_taxonomy_request import LinkEntityTaxonomyRequest
from ..models.update_journal_entry_request import UpdateJournalEntryRequest
from ..models.opening_balance_input import OpeningBalanceInput
from ..models.record_opening_balance_request import RecordOpeningBalanceRequest
from ..models.update_schedule_arm import UpdateScheduleArm
from ..models.update_schedule_request import UpdateScheduleRequest
from ..models.close_period_operation import ClosePeriodOperation
from ..models.preview_reconciliations_request import PreviewReconciliationsRequest
from ..models.preview_reconciliations_request_method import (
  PreviewReconciliationsRequestMethod,
)
from ..models.reconciliation_list_response import ReconciliationListResponse
from ..models.reconciliation_policy_response import ReconciliationPolicyResponse
from ..models.reconciliation_preview_response import ReconciliationPreviewResponse
from ..models.reconciliation_summary import ReconciliationSummary
from ..models.record_statement_balance_request import RecordStatementBalanceRequest
from ..models.refresh_reconciliations_request import RefreshReconciliationsRequest
from ..models.preview_reconciling_item_request import PreviewReconcilingItemRequest
from ..models.promote_obligations_request import PromoteObligationsRequest
from ..models.promote_obligations_response import PromoteObligationsResponse
from ..models.reconciling_item_plan import ReconcilingItemPlan
from ..models.resolve_reconciling_item_request import ResolveReconcilingItemRequest
from ..models.resolve_reconciling_item_request_disposition_type_0 import (
  ResolveReconcilingItemRequestDispositionType0,
)
from ..models.resolve_reconciling_item_request_status import (
  ResolveReconcilingItemRequestStatus,
)
from ..models.resolve_reconciling_item_response import ResolveReconcilingItemResponse
from ..models.learn_classification_defaults_request import (
  LearnClassificationDefaultsRequest,
)
from ..models.learn_classification_defaults_response import (
  LearnClassificationDefaultsResponse,
)
from ..models.accept_suggestions_request import AcceptSuggestionsRequest
from ..models.accept_suggestions_response import AcceptSuggestionsResponse
from ..models.set_reconciliation_policy_request import SetReconciliationPolicyRequest
from ..models.set_reconciliation_policy_request_statement_cycle_type_0 import (
  SetReconciliationPolicyRequestStatementCycleType0,
)
from ..models.sign_off_reconciliation_request import SignOffReconciliationRequest
from ..models.compute_metrics_request import ComputeMetricsRequest
from ..models.compute_metrics_response import ComputeMetricsResponse
from ..models.create_view_request import CreateViewRequest
from ..models.create_mapping_association_operation import (
  CreateMappingAssociationOperation,
)
from ..models.create_schedule_arm import CreateScheduleArm
from ..models.create_schedule_request import CreateScheduleRequest
from ..models.delete_mapping_association_operation import (
  DeleteMappingAssociationOperation,
)
from ..models.confirm_mapping_association_operation import (
  ConfirmMappingAssociationOperation,
)
from ..models.initialize_chart_of_accounts_request import (
  InitializeChartOfAccountsRequest,
)
from ..models.initialize_chart_of_accounts_request_entity_type_type_0 import (
  InitializeChartOfAccountsRequestEntityTypeType0,
)
from ..models.initialize_chart_of_accounts_request_template import (
  InitializeChartOfAccountsRequestTemplate,
)
from ..models.initialize_ledger_request import InitializeLedgerRequest
from ..models.create_publish_list_request import CreatePublishListRequest
from ..models.create_report_request import CreateReportRequest
from ..models.period_spec import PeriodSpec
from ..models.delete_publish_list_operation import DeletePublishListOperation
from ..models.delete_report_operation import DeleteReportOperation
from ..models.file_report_request import FileReportRequest
from ..models.regenerate_report_operation import RegenerateReportOperation
from ..models.transition_filing_status_request import TransitionFilingStatusRequest
from ..models.remove_publish_list_member_operation import (
  RemovePublishListMemberOperation,
)
from ..models.share_report_operation import ShareReportOperation
from ..models.block_source_graph_operation import BlockSourceGraphOperation
from ..models.unblock_source_graph_operation import UnblockSourceGraphOperation
from ..models.revoke_report_share_operation import RevokeReportShareOperation
from ..models.update_publish_list_operation import UpdatePublishListOperation
from ..models.reopen_period_operation import ReopenPeriodOperation
from ..models.set_close_target_operation import SetCloseTargetOperation
from ..models.change_calendar_start_request import ChangeCalendarStartRequest
from ..models.change_calendar_start_response import ChangeCalendarStartResponse
from ..models.bind_text_block_request import BindTextBlockRequest
from ..models.bind_text_block_response import BindTextBlockResponse
from ..models.create_taxonomy_block_request import CreateTaxonomyBlockRequest
from ..models.update_taxonomy_block_request import UpdateTaxonomyBlockRequest
from ..models.delete_taxonomy_block_request import DeleteTaxonomyBlockRequest
from ..models.evaluate_rules_request import EvaluateRulesRequest
from ..models.update_entity_request import UpdateEntityRequest

# Typed result models — used as facade method return types.
from ..models.association_response import AssociationResponse
from ..models.close_period_response import ClosePeriodResponse
from ..models.delete_information_block_response import DeleteInformationBlockResponse
from ..models.delete_result import DeleteResult
from ..models.delete_taxonomy_block_response import DeleteTaxonomyBlockResponse
from ..models.entity_taxonomy_response import EntityTaxonomyResponse
from ..models.evaluate_rules_response import EvaluateRulesResponse
from ..models.event_block_envelope import EventBlockEnvelope
from ..models.event_handler_response import EventHandlerResponse
from ..models.fiscal_calendar_response import FiscalCalendarResponse
from ..models.information_block_envelope import InformationBlockEnvelope
from ..models.initialize_chart_of_accounts_response import (
  InitializeChartOfAccountsResponse,
)
from ..models.initialize_ledger_response import InitializeLedgerResponse
from ..models.journal_entry_response import JournalEntryResponse
from ..models.ledger_agent_response import LedgerAgentResponse
from ..models.ledger_entity_response import LedgerEntityResponse
from ..models.preview_event_block_response import PreviewEventBlockResponse
from ..models.publish_list_member_response import PublishListMemberResponse
from ..models.publish_list_response import PublishListResponse
from ..models.report_response import ReportResponse
from ..models.schedule_created_response import ScheduleCreatedResponse
from ..models.share_report_response import ShareReportResponse
from ..models.block_source_graph_result import BlockSourceGraphResult
from ..models.blocked_source_graph_response import BlockedSourceGraphResponse
from ..models.revoke_report_share_response import RevokeReportShareResponse
from ..models.taxonomy_block_envelope import TaxonomyBlockEnvelope

from ..types import UNSET, Unset


# Captures the ``filename`` value from a Content-Disposition header, with
# or without quotes. Used by ``download_report_bundle`` to recover the
# server-suggested filename when writing the bundle to disk.
_FILENAME_PATTERN = re.compile(r'filename="?([^";]+)"?', re.IGNORECASE)

# Map the wire flavor strings the facade accepts to the GraphQL
# ``ReportDownloadFormat`` enum names used as query variables.
_DOWNLOAD_FORMAT_ALIASES = {
  "holon-jsonld": "HOLON_JSONLD",
  "holon-jsonld-lineage": "HOLON_JSONLD_LINEAGE",
  "databook": "DATABOOK",
  "workbook": "WORKBOOK",
  "xbrl-2.1": "XBRL_2_1",
  "tavi": "TAVI",
}


def _as_date(value: str | datetime.date) -> datetime.date:
  """An ISO ``YYYY-MM-DD`` string or a date, as the date the request models need."""
  if isinstance(value, datetime.date):
    return value
  return datetime.date.fromisoformat(value)


def _closed_request(model: Any, body: dict[str, Any]) -> Any:
  """Build a request whose model takes no extra fields, refusing a key it
  lacks: ``from_dict`` would drop it, and the call would run without it."""
  request = model.from_dict(body)
  unknown = sorted(set(body) - set(request.to_dict()))
  if unknown:
    raise ValueError(f"{model.__name__} has no field {', '.join(unknown)}")
  return request


def _parse_filename(content_disposition: str) -> str | None:
  """Extract the ``filename`` value from a Content-Disposition header.

  Returns ``None`` when the header is empty or doesn't carry a
  filename — the caller falls back to a synthesized name in that case.
  """
  if not content_disposition:
    return None
  match = _FILENAME_PATTERN.search(content_disposition)
  return match.group(1) if match else None


@dataclass
class ReportBundleDownload:
  """Result of downloading a Report's serialization bundle.

  ``content`` is the raw artifact bytes. ``filename`` is the
  server-suggested name (``{report_id}-g{generation}.{ext}``).
  ``path`` is populated when the caller passed a ``to=`` argument to
  :meth:`LedgerClient.download_report_bundle` — points at the file
  the SDK wrote to disk.
  """

  content: bytes
  filename: str
  format: str
  content_type: str
  generation_count: int | None
  path: Path | None = None


class LedgerClient:
  """High-level facade for the RoboLedger domain.

  Reads go through GraphQL at `/extensions/{graph_id}/graphql`;
  writes go through REST operation endpoints at
  `/extensions/roboledger/{graph_id}/operations/{operation_name}`.

  Every method takes `graph_id` as the first argument — the facade
  builds the per-graph GraphQL URL on each read, and passes it to the
  generated REST SDK on each write.
  """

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
    """Construct a fresh GraphQL client per call.

    Same shape as `_get_client()` — no long-lived connections; auth
    comes from the same config fields the REST path uses. `graph_id`
    is passed to `execute()`, not the constructor, because it shapes
    the URL.
    """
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

  # ── Helpers ─────────────────────────────────────────────────────────

  @staticmethod
  def _scope(entity_id: str | None) -> dict[str, Any] | None:
    """Variables for a read that takes only the entity scope. ``None`` is the
    group parent, and sends no variables, as before entities were an axis."""
    return {"entityId": entity_id} if entity_id else None

  def _query(
    self,
    graph_id: str,
    query: str,
    variables: dict[str, Any] | None = None,
    *,
    keep_null: frozenset[str] = frozenset(),
  ) -> dict[str, Any]:
    """Execute a read against the per-graph GraphQL endpoint.

    ``None`` values in ``variables`` are stripped before sending — the
    facade takes ``None`` to mean "not provided", and some Strawberry
    resolvers treat an explicit ``null`` differently from an unset arg.
    See ``strip_none_vars`` in ``graphql/client.py``. Variables named in
    ``keep_null`` are sent as an explicit ``null`` instead, for an argument
    whose ``null`` means "no filter".
    """
    cleaned = strip_none_vars(variables) if variables else None
    if variables and keep_null:
      cleaned = cleaned or {}
      for name in keep_null:
        if name in variables and variables[name] is None:
          cleaned[name] = None
    return self._get_graphql_client().execute(graph_id, query, cleaned)

  # The backend's `OperationEnvelope` is generic on the result type
  # (`OperationEnvelope[T]`). Each typed op generates a separate
  # `OperationEnvelope<ResultType>` attrs class in the SDK, with no
  # shared base — so an `isinstance(envelope, OperationEnvelope)` check
  # would reject typed ops like `create-event-block`. We duck-type on
  # the four envelope fields instead, which keeps the helper working
  # for every current and future typed op without import bookkeeping.
  _ENVELOPE_FIELDS = ("operation", "operation_id", "status", "result")

  def _is_envelope(self, value: Any) -> bool:
    return all(hasattr(value, f) for f in self._ENVELOPE_FIELDS)

  def _typed_result(
    self,
    label: str,
    envelope: Any,
    expected: type[Any],
    *,
    sentinel_on_empty: bool = False,
  ) -> Any:
    """Return ``envelope.result`` for typed-envelope facade methods.

    The calling facade method's return-type annotation advertises the
    expected typed class (e.g. ``LedgerAgentResponse``); the runtime
    return is whatever the SDK gave us:

    - In production the SDK has parsed the typed envelope into the
      generated attrs class — callers get autocomplete + ``.field``
      access.
    - In tests using dict mocks (or untyped envelopes), the result is
      a plain ``dict`` — callers can use either ``result["field"]`` or
      promote with ``ExpectedClass.from_dict(result)``.

    A ``None`` result is normalized to ``{"deleted": True}`` for
    delete-style returns to preserve the legacy sentinel behavior.

    Raises :class:`RuntimeError` only when the envelope itself is
    malformed (label included for debuggability).
    """
    result = envelope.result
    if result is None or (
      hasattr(result, "__class__") and "Unset" in result.__class__.__name__
    ):
      if sentinel_on_empty:
        # Delete-style ops historically returned {"deleted": True} when the
        # server omitted the result body. Preserve that sentinel for back-compat.
        return {"deleted": True}
      # Everything else advertises a real payload type. Returning the delete
      # sentinel here handed callers a success-shaped dict that satisfies no
      # field of the declared model — close_period reported {"deleted": True}
      # while declaring ClosePeriodResponse. Raise instead, matching the
      # TypeScript client's requireResult.
      raise RuntimeError(f"{label}: operation envelope had no result")
    return result

  def _call_op(self, label: str, response: Any) -> Any:
    """Common error handling for every generated op_* REST call.

    Returns the parsed envelope unchanged. Typed-envelope ops surface
    ``envelope.result`` as the SDK's typed attrs class (e.g.
    ``ReportResponse``); untyped ops (the plain ``OperationEnvelope``)
    surface it as the raw JSON value, usually a dict. Facade methods are responsible
    for asserting / casting the result to the type they advertise.
    """
    if response.status_code not in (HTTPStatus.OK, HTTPStatus.ACCEPTED):
      raise RuntimeError(
        f"{label} failed: {response.status_code}: {response.content!r}"
      )
    envelope = response.parsed
    if not self._is_envelope(envelope):
      raise RuntimeError(f"{label} failed: unexpected response shape: {envelope!r}")
    return envelope

  def _build_event_block_request(
    self,
    *,
    event_type: str,
    event_category: str,
    occurred_at: str,
    metadata: dict[str, Any],
    source: str = "manual",
    event_class: str = "economic",
    obligated_by_event_id: str | None = None,
    discharges_event_id: str | None = None,
  ) -> CreateEventBlockRequest:
    """Build a ``CreateEventBlockRequest`` for one of the registered handlers.

    ``occurred_at`` accepts either a date string (``YYYY-MM-DD``) — which
    is normalized to midnight UTC — or a full ISO-8601 timestamp.

    ``source`` describes who fired the event: ``manual`` (user-initiated,
    the default), ``schedule`` (recurring schedule fired), ``system``
    (internal automation), or the provider of a connection registered on
    the graph (``quickbooks``, ``plaid``, ...) or the ``source_name`` of an
    ``external`` one. The server refuses any other value.
    """
    if "T" not in occurred_at:
      occurred_dt = datetime.datetime.fromisoformat(f"{occurred_at}T00:00:00+00:00")
    else:
      occurred_dt = datetime.datetime.fromisoformat(occurred_at.replace("Z", "+00:00"))
    return CreateEventBlockRequest(
      event_type=event_type,
      event_category=CreateEventBlockRequestEventCategory(event_category),
      source=source,
      occurred_at=occurred_dt,
      apply_handlers=True,
      metadata=CreateEventBlockRequestMetadata.from_dict(metadata),
      event_class=CreateEventBlockRequestEventClass(event_class),
      obligated_by_event_id=obligated_by_event_id
      if obligated_by_event_id is not None
      else UNSET,
      discharges_event_id=discharges_event_id
      if discharges_event_id is not None
      else UNSET,
    )

  # ── Entity ──────────────────────────────────────────────────────────

  def get_entity(
    self, graph_id: str, entity_id: str | None = None
  ) -> LedgerEntity | None:
    """Get an entity of this graph: the group parent, or the one ``entity_id``
    names.

    Returns None when the ledger has no entity yet.
    """
    data = self._query(graph_id, GET_LEDGER_ENTITY_GQL, self._scope(entity_id))
    return GetLedgerEntity.model_validate(data).entity

  def list_entities(
    self, graph_id: str, source: str | None = None
  ) -> list[ListLedgerEntitiesEntities]:
    """List the graph's entities, optionally filtered by source system.

    The group parent is the row with ``is_parent``; a subsidiary names its
    ``parent_entity_id`` and may carry an ``ownership_pct``.
    """
    data = self._query(graph_id, LIST_LEDGER_ENTITIES_GQL, {"source": source})
    return ListLedgerEntities.model_validate(data).entities

  def update_entity(
    self, graph_id: str, updates: dict[str, Any]
  ) -> LedgerEntityResponse:
    """Update the entity for this graph. Only provided fields are applied."""
    body = UpdateEntityRequest.from_dict(updates)
    response = op_update_entity(graph_id=graph_id, body=body, client=self._get_client())
    envelope = self._call_op("Update entity", response)
    return self._typed_result("Update entity", envelope, LedgerEntityResponse)

  def create_entity(self, graph_id: str, body: dict[str, Any]) -> LedgerEntityResponse:
    """Create an entity in this graph.

    A graph's first entity becomes the group parent; every later one is a
    subsidiary of the parent unless ``parent_entity_id`` names another
    entity. ``ticker`` prefixes the entity's account names and is unique in
    the graph (derived from the name's initials when omitted).
    """
    request = CreateEntityRequest.from_dict(body)
    response = op_create_entity(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Create entity", response)
    return self._typed_result("Create entity", envelope, LedgerEntityResponse)

  # ── Summary ────────────────────────────────────────────────────────

  def get_summary(
    self, graph_id: str, entity_id: str | None = None
  ) -> LedgerSummary | None:
    """One entity's ledger counts and date range, with the graph's
    connection count and last sync time.

    Returns the codegen-typed ``LedgerSummary`` model (attribute access,
    snake_case) rather than a dict.
    """
    data = self._query(graph_id, GET_LEDGER_SUMMARY_GQL, self._scope(entity_id))
    return GetLedgerSummary.model_validate(data).summary

  # ── Accounts ────────────────────────────────────────────────────────

  def list_accounts(
    self,
    graph_id: str,
    classification: str | None = None,
    is_active: bool | None = None,
    limit: int = 100,
    offset: int = 0,
    entity_id: str | None = None,
  ) -> LedgerAccountsPage | None:
    """List CoA accounts with optional filters and pagination."""
    data = self._query(
      graph_id,
      LIST_LEDGER_ACCOUNTS_GQL,
      {
        "classification": classification,
        "isActive": is_active,
        "limit": limit,
        "offset": offset,
        "entityId": entity_id,
      },
    )
    return ListLedgerAccounts.model_validate(data).accounts

  def get_account_tree(
    self, graph_id: str, entity_id: str | None = None
  ) -> LedgerAccountTree | None:
    """Hierarchical Chart of Accounts (up to 4 levels deep)."""
    data = self._query(graph_id, GET_LEDGER_ACCOUNT_TREE_GQL, self._scope(entity_id))
    return GetLedgerAccountTree.model_validate(data).account_tree

  # ── Bank accounts ───────────────────────────────────────────────────

  def list_bank_accounts(
    self, graph_id: str, entity_id: str | None = None
  ) -> LedgerBankAccountList | None:
    """The group's bank and card accounts.

    Every chart account a feed books to, or that a source system types as a
    bank or card account, with the entity whose chart it is in (the books
    its lines go into), what writes to it (``source``: a feed provider,
    ``quickbooks``, or None for an account kept by hand) and the connection's
    status and last sync. ``entity_id`` narrows to one entity; None is the
    whole group.
    """
    data = self._query(graph_id, LIST_LEDGER_BANK_ACCOUNTS_GQL, {"entityId": entity_id})
    return ListLedgerBankAccounts.model_validate(data).bank_accounts

  def link_bank_account(
    self, graph_id: str, body: dict[str, Any]
  ) -> LinkBankAccountResponse:
    """Point a bank feed's account at a chart account.

    ``element_id`` links an existing account (its chart's entity takes the
    feed); ``entity_id`` alone creates one in that entity's chart. This is
    how a feed account is bound to a subsidiary: lines still in the inbox
    move with it, posted entries stay where they were posted. An account
    another connection already feeds is refused.
    """
    request = LinkBankAccountRequest.from_dict(body)
    response = op_link_bank_account(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Link bank account", response)
    return self._typed_result("Link bank account", envelope, LinkBankAccountResponse)

  def get_account_rollups(
    self,
    graph_id: str,
    mapping_id: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    entity_id: str | None = None,
  ) -> LedgerAccountRollups | None:
    """Accounts rolled up to reporting concepts via a mapping structure."""
    data = self._query(
      graph_id,
      GET_LEDGER_ACCOUNT_ROLLUPS_GQL,
      {
        "mappingId": mapping_id,
        "startDate": start_date,
        "endDate": end_date,
        "entityId": entity_id,
      },
    )
    return GetLedgerAccountRollups.model_validate(data).account_rollups

  # ── Transactions ────────────────────────────────────────────────────

  def list_transactions(
    self,
    graph_id: str,
    type: str | None = None,  # noqa: A002 — matches backend arg name
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 100,
    offset: int = 0,
    entity_id: str | None = None,
  ) -> LedgerTransactionsPage | None:
    """List transactions with optional type + date filters and pagination."""
    data = self._query(
      graph_id,
      LIST_LEDGER_TRANSACTIONS_GQL,
      {
        "type": type,
        "startDate": start_date,
        "endDate": end_date,
        "limit": limit,
        "offset": offset,
        "entityId": entity_id,
      },
    )
    return ListLedgerTransactions.model_validate(data).transactions

  def get_transaction(
    self, graph_id: str, transaction_id: str
  ) -> LedgerTransaction | None:
    """Get transaction detail with entries + line items."""
    data = self._query(
      graph_id, GET_LEDGER_TRANSACTION_GQL, {"transactionId": transaction_id}
    )
    return GetLedgerTransaction.model_validate(data).transaction

  # ── Journal entries ─────────────────────────────────────────────────

  def list_journal_entries(
    self,
    graph_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    status: str | None = None,
    type: str | None = None,  # noqa: A002 — matches backend arg name
    provenance: str | None = None,
    transaction_id: str | None = None,
    limit: int = 100,
    offset: int = 0,
    entity_id: str | None = None,
  ) -> LedgerJournalEntriesPage | None:
    """List journal entries with their line items, newest first.

    The entry-centric read. Unlike :meth:`list_transactions`, which walks
    transactions and hangs entries off them, this returns an entry
    whether or not it has a parent transaction — and entries created by
    the schedule engine and the event handlers have none, so they appear
    in no transaction-based listing. ``transaction_id`` on each result is
    ``None`` for such a standalone entry rather than absent data.

    Filter by ``provenance`` (``schedule_derived`` for what a period
    close posted), ``type`` (``adjusting`` / ``closing``), ``status``, or
    a parent ``transaction_id``.
    """
    data = self._query(
      graph_id,
      LIST_LEDGER_JOURNAL_ENTRIES_GQL,
      {
        "startDate": start_date,
        "endDate": end_date,
        "status": status,
        "type": type,
        "provenance": provenance,
        "transactionId": transaction_id,
        "limit": limit,
        "offset": offset,
        "entityId": entity_id,
      },
    )
    return ListLedgerJournalEntries.model_validate(data).journal_entries

  # ── Event blocks (inbox surface) ───────────────────────────────────

  def list_event_blocks(
    self,
    graph_id: str,
    event_type: str | None = None,
    event_category: str | None = None,
    status: str | None = None,
    agent_id: str | None = None,
    source: str | None = None,
    limit: int = 50,
    offset: int = 0,
    is_reconciling_item: bool | None = None,
    entity_id: str | None = None,
    external_id: str | None = None,
  ) -> list[ListLedgerEventBlocksEventBlocks]:
    """List captured event blocks (inbox surface).

    ``is_reconciling_item=True`` narrows to posted events whose source
    payload changed afterwards and that await a decision. ``external_id``
    with ``source`` names at most one event: the one a source sent under
    that id of its own.
    """
    data = self._query(
      graph_id,
      LIST_LEDGER_EVENT_BLOCKS_GQL,
      {
        "eventType": event_type,
        "eventCategory": event_category,
        "status": status,
        "agentId": agent_id,
        "source": source,
        "externalId": external_id,
        "isReconcilingItem": is_reconciling_item,
        "limit": limit,
        "offset": offset,
        "entityId": entity_id,
      },
    )
    return ListLedgerEventBlocks.model_validate(data).event_blocks

  def get_event_block(self, graph_id: str, event_id: str) -> LedgerEventBlock | None:
    """Get event block detail by id."""
    data = self._query(graph_id, GET_LEDGER_EVENT_BLOCK_GQL, {"id": event_id})
    return GetLedgerEventBlock.model_validate(data).event_block

  # ── Agents (REA counterparties) ────────────────────────────────────

  def list_agents(
    self,
    graph_id: str,
    agent_type: str | None = None,
    source: str | None = None,
    is_active: bool | None = True,
    limit: int = 50,
    offset: int = 0,
  ) -> list[ListLedgerAgentsAgents]:
    """List agents (customers, vendors, employees): active ones by default,
    inactive with ``is_active=False``, all with ``is_active=None``."""
    data = self._query(
      graph_id,
      LIST_LEDGER_AGENTS_GQL,
      {
        "agentType": agent_type,
        "source": source,
        "isActive": is_active,
        "limit": limit,
        "offset": offset,
      },
      keep_null=frozenset({"isActive"}),
    )
    return ListLedgerAgents.model_validate(data).agents

  def get_agent(self, graph_id: str, agent_id: str) -> LedgerAgent | None:
    """Get agent detail by id."""
    data = self._query(graph_id, GET_LEDGER_AGENT_GQL, {"id": agent_id})
    return GetLedgerAgent.model_validate(data).agent

  # ── Trial balance ──────────────────────────────────────────────────

  def get_trial_balance(
    self,
    graph_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    entity_id: str | None = None,
    *,
    dimension_type: str | None = None,
    dimension_member_id: str | None = None,
  ) -> TrialBalance | None:
    """Trial balance by raw CoA account. ``dimension_type`` with
    ``dimension_member_id`` sums one management dimension member's lines
    (``"unallocated"`` for the lines no member of the axis tags); such a
    balance need not foot, and says so in ``sliced``."""
    data = self._query(
      graph_id,
      GET_LEDGER_TRIAL_BALANCE_GQL,
      {
        "startDate": start_date,
        "endDate": end_date,
        "entityId": entity_id,
        "dimensionType": dimension_type,
        "dimensionMemberId": dimension_member_id,
      },
    )
    return GetLedgerTrialBalance.model_validate(data).trial_balance

  def get_account_register(
    self,
    graph_id: str,
    account_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    entity_id: str | None = None,
    *,
    dimension_type: str | None = None,
    dimension_member_id: str | None = None,
    flow_element_id: str | None = None,
    include_drafts: bool = False,
    after: str | None = None,
    limit: int | None = None,
  ) -> AccountRegister | None:
    """One entity's posted lines on one account, oldest first, each with the
    balance it leaves, between an opening and a closing balance that agree
    with the trial balance. An income or expense account opens at the fiscal
    year's start. ``after`` takes the last page's ``next_cursor``; a dimension
    pair or ``flow_element_id`` reads one slice, and says so in ``sliced``."""
    data = self._query(
      graph_id,
      GET_LEDGER_ACCOUNT_REGISTER_GQL,
      {
        "accountId": account_id,
        "startDate": start_date,
        "endDate": end_date,
        "entityId": entity_id,
        "dimensionType": dimension_type,
        "dimensionMemberId": dimension_member_id,
        "flowElementId": flow_element_id,
        "includeDrafts": include_drafts,
        "after": after,
        "limit": limit,
      },
    )
    return GetLedgerAccountRegister.model_validate(data).account_register

  # ── Management dimensions ─────────────────────────────────────────────

  def get_dimensions(
    self,
    graph_id: str,
    *,
    dimension_type: str | None = None,
    include_inactive: bool = False,
  ) -> ListLedgerDimensionsDimensions | None:
    """The graph's management dimension members (departments, classes,
    locations, projects), by axis then name, each with how many lines carry
    it. ``types`` lists the axes the graph has members on; retired members
    are left out unless ``include_inactive``."""
    data = self._query(
      graph_id,
      LIST_LEDGER_DIMENSIONS_GQL,
      {"dimensionType": dimension_type, "includeInactive": include_inactive},
    )
    return ListLedgerDimensions.model_validate(data).dimensions

  def create_dimension(
    self,
    graph_id: str,
    body: dict[str, Any],
    idempotency_key: str | None = None,
  ) -> DimensionResponse:
    """Add a member to a management dimension (``dimension_type``:
    department, class, location, project, or an axis of your own). ``value``
    defaults to a slug of the name; a duplicate key is refused (409)."""
    request = CreateDimensionRequest.from_dict(body)
    response = op_create_dimension(
      graph_id=graph_id,
      body=request,
      client=self._get_client(),
      idempotency_key=idempotency_key if idempotency_key is not None else UNSET,
    )
    envelope = self._call_op("Create dimension", response)
    return self._typed_result("Create dimension", envelope, DimensionResponse)

  def update_dimension(
    self,
    graph_id: str,
    body: dict[str, Any],
  ) -> DimensionResponse:
    """Rename a member, or retire it with ``is_active=False``: it stays on the
    lines that carry it and goes on no new ones. A member synced from
    QuickBooks keeps QuickBooks's name."""
    request = UpdateDimensionRequest.from_dict(body)
    response = op_update_dimension(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Update dimension", response)
    return self._typed_result("Update dimension", envelope, DimensionResponse)

  def get_mapped_trial_balance(
    self,
    graph_id: str,
    mapping_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
  ) -> MappedTrialBalance | None:
    """Trial balance rolled up to GAAP reporting concepts via a mapping.

    A row with ``part_of`` set is a breakdown of the concept it names: its
    accounts are already in that concept's row. Read the grand totals from
    the response's ``total_debits`` / ``total_credits``, which count each
    account once, never by summing the rows.
    """
    data = self._query(
      graph_id,
      GET_LEDGER_MAPPED_TRIAL_BALANCE_GQL,
      {"mappingId": mapping_id, "startDate": start_date, "endDate": end_date},
    )
    return GetLedgerMappedTrialBalance.model_validate(data).mapped_trial_balance

  # ── Taxonomy ────────────────────────────────────────────────────────

  def get_reporting_taxonomy(self, graph_id: str) -> ReportingTaxonomy | None:
    """The locked US GAAP reporting taxonomy for this graph."""
    data = self._query(graph_id, GET_LEDGER_REPORTING_TAXONOMY_GQL)
    return GetLedgerReportingTaxonomy.model_validate(data).reporting_taxonomy

  def list_taxonomies(
    self, graph_id: str, taxonomy_type: str | None = None
  ) -> list[ListLedgerTaxonomiesTaxonomiesTaxonomies]:
    """List active taxonomies with optional type filter."""
    data = self._query(
      graph_id, LIST_LEDGER_TAXONOMIES_GQL, {"taxonomyType": taxonomy_type}
    )
    page = ListLedgerTaxonomies.model_validate(data).taxonomies
    return page.taxonomies if page else []

  def create_taxonomy_block(
    self, graph_id: str, body: dict[str, Any], idempotency_key: str | None = None
  ) -> TaxonomyBlockEnvelope:
    """Create a taxonomy block atomically (taxonomy + structures +
    elements + associations + rules in one envelope).
    """
    request = CreateTaxonomyBlockRequest.from_dict(body)
    response = op_create_taxonomy_block(
      graph_id=graph_id,
      body=request,
      client=self._get_client(),
      idempotency_key=idempotency_key if idempotency_key is not None else UNSET,
    )
    envelope = self._call_op("Create taxonomy block", response)
    return self._typed_result("Create taxonomy block", envelope, TaxonomyBlockEnvelope)

  def update_taxonomy_block(
    self, graph_id: str, body: dict[str, Any]
  ) -> TaxonomyBlockEnvelope:
    """Update a taxonomy block — add/update/remove elements, structures, associations, or rules."""
    request = UpdateTaxonomyBlockRequest.from_dict(body)
    response = op_update_taxonomy_block(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Update taxonomy block", response)
    return self._typed_result("Update taxonomy block", envelope, TaxonomyBlockEnvelope)

  def delete_taxonomy_block(
    self, graph_id: str, taxonomy_id: str, reason: str, cascade_facts: bool = False
  ) -> DeleteTaxonomyBlockResponse:
    """Delete a taxonomy block. Cascades through elements, structures, and associations."""
    request = DeleteTaxonomyBlockRequest.from_dict(
      {"taxonomy_id": taxonomy_id, "reason": reason, "cascade_facts": cascade_facts}
    )
    response = op_delete_taxonomy_block(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Delete taxonomy block", response)
    return self._typed_result(
      "Delete taxonomy block",
      envelope,
      DeleteTaxonomyBlockResponse,
      sentinel_on_empty=True,
    )

  def bind_text_block(
    self, graph_id: str, body: dict[str, Any], idempotency_key: str | None = None
  ) -> BindTextBlockResponse:
    """Bind a platform Document (or one section) to a disclosure element
    as a Nonnumeric text-block fact in a standing 'disclosure' FactSet.

    ``body`` mirrors BindTextBlockRequest: document_id, structure_id,
    exactly one of element_id / element_qname, period_start, period_end,
    plus optional section_id / entity_id. Re-binding the same element
    and period replaces the fact (``replaced=True`` in the response).
    """
    request = BindTextBlockRequest.from_dict(body)
    response = op_bind_text_block(
      graph_id=graph_id,
      body=request,
      client=self._get_client(),
      idempotency_key=idempotency_key if idempotency_key is not None else UNSET,
    )
    envelope = self._call_op("Bind text block", response)
    return self._typed_result("Bind text block", envelope, BindTextBlockResponse)

  def link_entity_taxonomy(
    self,
    graph_id: str,
    taxonomy_id: str,
    basis: str = "chart_of_accounts",
    is_primary: bool = True,
    adoption_context: str | None = "voluntary",
    entity_id: str | None = None,
  ) -> EntityTaxonomyResponse:
    """Link an entity to a taxonomy (ENTITY_HAS_TAXONOMY edge): ``entity_id``,
    or the group parent when omitted.

    Idempotent — returns existing linkage if already present.
    """
    fields: dict[str, Any] = {
      "taxonomy_id": taxonomy_id,
      "basis": basis,
      "is_primary": is_primary,
      "adoption_context": adoption_context,
    }
    if entity_id is not None:
      fields["entity_id"] = entity_id
    body = LinkEntityTaxonomyRequest.from_dict(fields)
    response = op_link_entity_taxonomy(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Link entity taxonomy", response)
    return self._typed_result("Link entity taxonomy", envelope, EntityTaxonomyResponse)

  def list_elements(
    self,
    graph_id: str,
    taxonomy_id: str | None = None,
    source: str | None = None,
    classification: str | None = None,
    is_abstract: bool | None = None,
    include_inactive: bool = False,
    limit: int = 100,
    offset: int = 0,
  ) -> LedgerElementsPage | None:
    """List elements (CoA accounts, GAAP concepts, etc.) with filters;
    ``include_inactive`` adds retired accounts, to reactivate one."""
    data = self._query(
      graph_id,
      LIST_LEDGER_ELEMENTS_GQL,
      {
        "taxonomyId": taxonomy_id,
        "source": source,
        "classification": classification,
        "isAbstract": is_abstract,
        "includeInactive": include_inactive,
        "limit": limit,
        "offset": offset,
      },
    )
    return ListLedgerElements.model_validate(data).elements

  def list_unmapped_elements(
    self, graph_id: str, mapping_id: str | None = None
  ) -> list[ListLedgerUnmappedElementsUnmappedElements]:
    """CoA elements not yet mapped to a reporting concept."""
    data = self._query(
      graph_id, LIST_LEDGER_UNMAPPED_ELEMENTS_GQL, {"mappingId": mapping_id}
    )
    return ListLedgerUnmappedElements.model_validate(data).unmapped_elements

  # ── Structures / mappings ──────────────────────────────────────────

  def list_structures(
    self,
    graph_id: str,
    taxonomy_id: str | None = None,
    block_type: str | None = None,
  ) -> list[ListLedgerStructuresStructuresStructures]:
    """List reporting structures (IS, BS, CF, schedules) with optional filters."""
    data = self._query(
      graph_id,
      LIST_LEDGER_STRUCTURES_GQL,
      {"taxonomyId": taxonomy_id, "blockType": block_type},
    )
    page = ListLedgerStructures.model_validate(data).structures
    return page.structures if page else []

  def list_mappings(
    self, graph_id: str, *, entity_id: str | None = None
  ) -> list[ListLedgerMappingsMappingsStructures]:
    """List active CoA→reporting mapping structures, the book mapping first.

    Each carries ``framework``: the reporting framework it maps the chart
    into (a chart holds one mapping per framework), and ``entity_id``: the
    entity whose chart it maps from, so whose reports it can produce.
    ``entity_id`` keeps that entity's mappings only.
    """
    data = self._query(graph_id, LIST_LEDGER_MAPPINGS_GQL, {"entityId": entity_id})
    page = ListLedgerMappings.model_validate(data).mappings
    return page.structures if page else []

  def get_mapping(self, graph_id: str, mapping_id: str) -> LedgerMapping | None:
    """Get a mapping structure with all its associations."""
    data = self._query(graph_id, GET_LEDGER_MAPPING_GQL, {"mappingId": mapping_id})
    return GetLedgerMapping.model_validate(data).mapping

  def get_mapping_coverage(
    self, graph_id: str, mapping_id: str
  ) -> MappingCoverage | None:
    """Mapping coverage stats — how many CoA elements are mapped.

    ``coverage_percent`` counts every mapped element. ``unreachable`` lists the
    mapped ones whose target no statement rolls up, so 100% coverage with a
    nonzero ``unreachable_count`` still leaves accounts off the statements.
    """
    data = self._query(
      graph_id, GET_LEDGER_MAPPING_COVERAGE_GQL, {"mappingId": mapping_id}
    )
    return GetLedgerMappingCoverage.model_validate(data).mapping_coverage

  def get_mapping_candidates(
    self, graph_id: str, classification: str, *, entity_id: str | None = None
  ) -> list[MappingCandidatesMappingCandidates]:
    """rs-gaap concepts a CoA element of the given EFS ``classification``
    (asset / liability / equity / revenue / expense) may map to — limited
    to concepts that render under the Reporting Style of the entity whose
    chart is being mapped (``entity_id``, default the group parent), with
    statement-level subtotals excluded. Use this to populate the mapping
    picker so it never offers an unreachable target.
    """
    data = self._query(
      graph_id,
      MAPPING_CANDIDATES_GQL,
      {"classification": classification, "entityId": entity_id},
    )
    return MappingCandidates.model_validate(data).mapping_candidates

  def get_flow_candidates(
    self, graph_id: str, *, entity_id: str | None = None
  ) -> list[FlowCandidatesFlowCandidates]:
    """The cash flow rows a line may be tagged with: the leaf investing and
    financing rows of the entity's cash flow statement under its Reporting
    Style (``entity_id``, default the group parent), by section then name.
    A flow is a second classification beside the account — it overrides the
    account's default flow on the cash flow and equity statements — and this
    is the set the write path accepts, so a picker built from it never
    offers a row the statement cannot present. The ``qname`` is what a bank
    line's ``classified_flow_qname`` and a journal-entry line's
    ``flow_qname`` take.
    """
    data = self._query(graph_id, FLOW_CANDIDATES_GQL, {"entityId": entity_id})
    return FlowCandidates.model_validate(data).flow_candidates

  def create_mapping_association(
    self,
    graph_id: str,
    mapping_id: str,
    from_element_id: str,
    to_element_id: str,
    confidence: float = 1.0,
    replaces_association_id: str | None = None,
    reason: str | None = None,
  ) -> AssociationResponse:
    """Create a manual mapping association between two elements.

    To remap an account, pass its current arc as ``replaces_association_id``
    (and a ``reason``): the move is one write, judged as a reclassification.
    """
    body = CreateMappingAssociationOperation(
      mapping_id=mapping_id,
      from_element_id=from_element_id,
      to_element_id=to_element_id,
      confidence=confidence,
      replaces_association_id=(
        replaces_association_id if replaces_association_id is not None else UNSET
      ),
      reason=reason if reason is not None else UNSET,
    )
    response = op_create_mapping_association(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Create mapping association", response)
    return self._typed_result(
      "Create mapping association", envelope, AssociationResponse
    )

  def confirm_mapping_association(
    self, graph_id: str, mapping_id: str, association_id: str
  ) -> AssociationResponse:
    """Confirm a mapping association: a person has reviewed it and it is right.

    Stamps ``approved_by`` on the association and returns it; a confirmed
    association no longer reads as awaiting review. Not available over MCP.
    """
    body = ConfirmMappingAssociationOperation(
      mapping_id=mapping_id, association_id=association_id
    )
    response = op_confirm_mapping_association(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Confirm mapping association", response)
    return self._typed_result(
      "Confirm mapping association", envelope, AssociationResponse
    )

  def delete_mapping_association(
    self, graph_id: str, mapping_id: str, association_id: str
  ) -> DeleteResult:
    """Delete a mapping association."""
    body = DeleteMappingAssociationOperation(
      mapping_id=mapping_id, association_id=association_id
    )
    response = op_delete_mapping_association(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Delete mapping association", response)
    return self._typed_result(
      "Delete mapping association", envelope, DeleteResult, sentinel_on_empty=True
    )

  def auto_map_elements(self, graph_id: str, mapping_id: str) -> dict[str, Any]:
    """Start the AI mapping operator on a mapping (async, on the background
    worker). Returns an operation ack: ``operation_id`` and ``status``;
    follow it with ``monitor_operation``."""
    body = AutoMapElementsOperation(mapping_id=mapping_id)
    response = op_auto_map_elements(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Auto-map elements", response)
    return {"operation_id": envelope.operation_id, "status": envelope.status}

  # ── Information Blocks ─────────────────────────────────────────────

  def get_information_block(
    self,
    graph_id: str,
    block_id: str,
    *,
    scenario_id: str | None = None,
    series: bool | None = None,
    series_history: int | None = None,
    series_forecast: int | None = None,
    entity_id: str | None = None,
  ) -> InformationBlock | None:
    """Fetch an Information Block envelope by id — the cross-block-type read.

    Returns ``None`` when the block doesn't exist or its type isn't
    registered.

    ``scenario_id`` selects the FactSet slice: ``None`` = actuals; a
    forecast block's structure id = that scenario's parallel universe
    (statement envelopes bind its latest computed month, metric
    envelopes extend the series with "(forecast)"-labeled columns).

    ``series`` renders a statement block as its whole report-set time
    series — one column per period; combined with ``scenario_id`` the
    columns cross the actuals/forecast seam and forecast columns carry
    ``periods[].forecast == True``. Non-statement block types ignore it
    (metric envelopes are always the full series).

    ``series_history`` / ``series_forecast`` window the series to its
    seam-adjacent columns — the last N actual columns and the first N
    forecast columns; ``None`` = unbounded.

    ``entity_id`` picks whose books a block shared by the group reads
    (statements, metrics, disclosures); ``None`` = the scenario's entity,
    else the group parent. A schedule, reconciliation or forecast always
    reads its own entity's. The envelope's ``entity_id`` names the entity
    it read.
    """
    data = self._query(
      graph_id,
      GET_INFORMATION_BLOCK_GQL,
      {
        "id": block_id,
        "scenarioId": scenario_id,
        "series": series,
        "seriesHistory": series_history,
        "seriesForecast": series_forecast,
        "entityId": entity_id,
      },
    )
    return GetInformationBlock.model_validate(data).information_block

  def list_information_blocks(
    self,
    graph_id: str,
    *,
    block_type: str | None = None,
    category: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    scenario_id: str | None = None,
    entity_id: str | None = None,
  ) -> list[ListInformationBlocksInformationBlocks]:
    """List Information Block envelopes, optionally filtered.

    Replaces the old ``list_schedules`` method — use
    ``block_type='schedule'`` for the same set of blocks.
    ``scenario_id`` (a forecast block's structure id) threads into each
    envelope's FactSet binding.

    ``entity_id`` (``None`` = the scenario's entity, else the group
    parent) lists the blocks shared by the group plus that entity's own
    schedules, reconciliations and forecasts, never another entity's;
    shared blocks read its books.
    """
    data = self._query(
      graph_id,
      LIST_INFORMATION_BLOCKS_GQL,
      {
        "blockType": block_type,
        "category": category,
        "limit": limit,
        "offset": offset,
        "scenarioId": scenario_id,
        "entityId": entity_id,
      },
    )
    return ListInformationBlocks.model_validate(data).information_blocks

  def list_information_block_summaries(
    self,
    graph_id: str,
    *,
    block_type: str | None = None,
    category: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    scenario_id: str | None = None,
    entity_id: str | None = None,
  ) -> list[ListInformationBlockSummariesInformationBlockSummaries]:
    """List Information Blocks as identities and counts, one row per block.

    The rows, filters, order and page of ``list_information_blocks``, read
    in one query instead of an envelope build per block — the call that
    fills a picker. ``fact_count > 0`` marks a block whose envelope carries
    facts (a library-seeded structure variant carries none); a block's
    atoms come from ``get_information_block``.
    """
    data = self._query(
      graph_id,
      LIST_INFORMATION_BLOCK_SUMMARIES_GQL,
      {
        "blockType": block_type,
        "category": category,
        "limit": limit,
        "offset": offset,
        "scenarioId": scenario_id,
        "entityId": entity_id,
      },
    )
    return ListInformationBlockSummaries.model_validate(
      data
    ).information_block_summaries

  def create_information_block(
    self,
    graph_id: str,
    body: CreateForecastArm | CreateLegacyArm | CreateScheduleArm,
    *,
    idempotency_key: str | None = None,
  ) -> InformationBlockEnvelope:
    """Create an Information Block of any registered block_type.

    Generic wrapper over ``create-information-block``. Pass a typed
    arm body (``CreateScheduleArm``, ``CreateForecastArm``, or
    ``CreateLegacyArm``) — the discriminator routes server-side to
    the correct dispatch handler.

    Convenience methods exist for specific block types — e.g.
    ``create_schedule()`` builds + posts a ``CreateScheduleArm``.
    """
    response = op_create_information_block(
      graph_id=graph_id,
      body=body,
      client=self._get_client(),
      idempotency_key=idempotency_key if idempotency_key is not None else UNSET,
    )
    envelope = self._call_op("Create information block", response)
    return self._typed_result(
      "Create information block", envelope, InformationBlockEnvelope
    )

  def update_information_block(
    self,
    graph_id: str,
    body: UpdateForecastArm | UpdateLegacyArm | UpdateScheduleArm,
  ) -> InformationBlockEnvelope:
    """Update an Information Block. Generic wrapper over
    ``update-information-block``."""
    response = op_update_information_block(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Update information block", response)
    return self._typed_result(
      "Update information block", envelope, InformationBlockEnvelope
    )

  def delete_information_block(
    self,
    graph_id: str,
    body: DeleteForecastArm | DeleteLegacyArm | DeleteScheduleArm,
  ) -> DeleteInformationBlockResponse:
    """Delete an Information Block. Generic wrapper over
    ``delete-information-block``."""
    response = op_delete_information_block(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Delete information block", response)
    return self._typed_result(
      "Delete information block",
      envelope,
      DeleteInformationBlockResponse,
      sentinel_on_empty=True,
    )

  # ── Schedules ──────────────────────────────────────────────────────

  @staticmethod
  def _schedule_payload(
    *,
    name: str,
    element_ids: list[str],
    period_start: str,
    period_end: str,
    monthly_amount: int | None,
    debit_element_id: str,
    credit_element_id: str,
    entry_type: str,
    memo_template: str,
    taxonomy_id: str | None,
    method: str | None,
    original_amount: int | None,
    residual_value: int | None,
    useful_life_months: int | None,
    asset_element_id: str | None,
    auto_reverse: bool,
    booked_on: str | None,
    entity_id: str | None,
    periodic_amounts: list[int] | None,
    loan_terms: dict[str, Any] | None,
    legs: list[dict[str, Any]] | None,
    dimension_ids: list[str] | None,
    closed_through: str | None,
  ) -> dict[str, Any]:
    """The schedule definition ``create_schedule`` and ``preview_schedule``
    send, as the request's dict. Only what the caller set is sent, so the
    server's defaults apply to the rest."""
    entry_template: dict[str, Any] = {
      "debit_element_id": debit_element_id,
      "credit_element_id": credit_element_id,
      "entry_type": entry_type,
      "memo_template": memo_template,
      "auto_reverse": auto_reverse,
    }
    if legs:
      entry_template["legs"] = legs
    if dimension_ids:
      entry_template["dimension_ids"] = dimension_ids
    payload: dict[str, Any] = {
      "name": name,
      "element_ids": element_ids,
      "period_start": period_start,
      "period_end": period_end,
      "entry_template": entry_template,
    }
    if monthly_amount is not None:
      payload["monthly_amount"] = monthly_amount
    if taxonomy_id:
      payload["taxonomy_id"] = taxonomy_id
    if entity_id:
      payload["entity_id"] = entity_id
    if closed_through is not None:
      payload["closed_through"] = closed_through
    schedule_metadata: dict[str, Any] = {}
    if method:
      schedule_metadata["method"] = method
    if original_amount is not None:
      schedule_metadata["original_amount"] = original_amount
    if residual_value is not None:
      schedule_metadata["residual_value"] = residual_value
    if useful_life_months is not None:
      schedule_metadata["useful_life_months"] = useful_life_months
    if asset_element_id:
      schedule_metadata["asset_element_id"] = asset_element_id
    if booked_on is not None:
      schedule_metadata["booked_on"] = booked_on
    if periodic_amounts is not None:
      schedule_metadata["periodic_amounts"] = periodic_amounts
    if loan_terms is not None:
      schedule_metadata["loan_terms"] = loan_terms
    if schedule_metadata:
      payload["schedule_metadata"] = schedule_metadata
    return payload

  def create_schedule(
    self,
    graph_id: str,
    *,
    name: str,
    element_ids: list[str],
    period_start: str,
    period_end: str,
    monthly_amount: int | None = None,
    debit_element_id: str,
    credit_element_id: str,
    entry_type: str = "closing",
    memo_template: str = "",
    taxonomy_id: str | None = None,
    method: str | None = None,
    original_amount: int | None = None,
    residual_value: int | None = None,
    useful_life_months: int | None = None,
    asset_element_id: str | None = None,
    auto_reverse: bool = False,
    booked_on: str | None = None,
    entity_id: str | None = None,
    periodic_amounts: list[int] | None = None,
    loan_terms: dict[str, Any] | None = None,
    legs: list[dict[str, Any]] | None = None,
    dimension_ids: list[str] | None = None,
    closed_through: str | None = None,
  ) -> InformationBlockEnvelope:
    """Create a new schedule with pre-generated monthly facts.

    ``closed_through`` (``YYYY-MM-DD``) treats the schedule's months through
    that date as already booked; omitted, the calendar's history end.

    Three methods. Straight-line (the default) spreads ``monthly_amount``
    over the months, the last absorbing rounding. ``method="custom"`` takes
    ``periodic_amounts`` instead: one cents value per month, non-negative,
    summing to ``original_amount`` less ``residual_value``.
    ``method="effective_interest"`` is a loan: ``loan_terms`` (the fields of
    :class:`~robosystems_client.models.loan_terms_request.LoanTermsRequest`:
    ``principal``, ``annual_rate``, ``start_date``, ``note_element_id``, the
    day count, payment frequency and amount, ``interest_only``,
    ``maturity_date``) computes the amortization table, and ``legs`` (each
    ``{"element_id", "side", "amount_source"}``) say which table column each
    line of the period's entry takes; ``debit_element_id`` names the
    interest debit leg and ``credit_element_id`` one credit leg.

    ``booked_on`` (``YYYY-MM-DD``) is the day the schedule's cost went on
    the books, when that is before its first period. The schedule
    reconciliation carries the cost from that day.

    ``entity_id`` is the entity whose books the schedule belongs to;
    ``None`` = the group parent. :meth:`preview_schedule` takes the same
    arguments and shows the roll-forward without creating anything.
    """
    payload_dict = self._schedule_payload(
      name=name,
      element_ids=element_ids,
      period_start=period_start,
      period_end=period_end,
      monthly_amount=monthly_amount,
      debit_element_id=debit_element_id,
      credit_element_id=credit_element_id,
      entry_type=entry_type,
      memo_template=memo_template,
      taxonomy_id=taxonomy_id,
      method=method,
      original_amount=original_amount,
      residual_value=residual_value,
      useful_life_months=useful_life_months,
      asset_element_id=asset_element_id,
      auto_reverse=auto_reverse,
      booked_on=booked_on,
      entity_id=entity_id,
      periodic_amounts=periodic_amounts,
      loan_terms=loan_terms,
      legs=legs,
      dimension_ids=dimension_ids,
      closed_through=closed_through,
    )
    payload = CreateScheduleRequest.from_dict(payload_dict)
    body = CreateScheduleArm(block_type="schedule", payload=payload)
    response = op_create_information_block(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Create schedule", response)
    return self._typed_result("Create schedule", envelope, InformationBlockEnvelope)

  def preview_schedule(
    self,
    graph_id: str,
    *,
    name: str,
    element_ids: list[str],
    period_start: str,
    period_end: str,
    monthly_amount: int | None = None,
    debit_element_id: str,
    credit_element_id: str,
    entry_type: str = "closing",
    memo_template: str = "",
    taxonomy_id: str | None = None,
    method: str | None = None,
    original_amount: int | None = None,
    residual_value: int | None = None,
    useful_life_months: int | None = None,
    asset_element_id: str | None = None,
    auto_reverse: bool = False,
    booked_on: str | None = None,
    entity_id: str | None = None,
    periodic_amounts: list[int] | None = None,
    loan_terms: dict[str, Any] | None = None,
    legs: list[dict[str, Any]] | None = None,
    dimension_ids: list[str] | None = None,
    replaces_structure_id: str | None = None,
    closed_through: str | None = None,
  ) -> PreviewScheduleResponse:
    """Generate a schedule from a definition without keeping it.

    The same generator and guards as :meth:`create_schedule`, run and
    rolled back. The response carries ``envelope`` (what create would leave;
    its ids provisional), ``roll_forward`` (the balance the schedule carries
    period by period, with a loan's interest, payment, principal and current
    portion) and ``warnings`` naming any active schedule already posting the
    same accounts in the same months. A definition create would refuse is
    refused here with the period that breaks. With ``replaces_structure_id``
    (the schedule being edited or recreated), ``replaces`` says what it has
    posted and the path the change takes: ``rebuild`` (save through
    :meth:`rebuild_schedule`) while nothing has posted,
    ``terminate_and_succeed`` after.
    """
    payload_dict = self._schedule_payload(
      name=name,
      element_ids=element_ids,
      period_start=period_start,
      period_end=period_end,
      monthly_amount=monthly_amount,
      debit_element_id=debit_element_id,
      credit_element_id=credit_element_id,
      entry_type=entry_type,
      memo_template=memo_template,
      taxonomy_id=taxonomy_id,
      method=method,
      original_amount=original_amount,
      residual_value=residual_value,
      useful_life_months=useful_life_months,
      asset_element_id=asset_element_id,
      auto_reverse=auto_reverse,
      booked_on=booked_on,
      entity_id=entity_id,
      periodic_amounts=periodic_amounts,
      loan_terms=loan_terms,
      legs=legs,
      dimension_ids=dimension_ids,
      closed_through=closed_through,
    )
    if replaces_structure_id:
      payload_dict["replaces_structure_id"] = replaces_structure_id
    body = PreviewScheduleRequest.from_dict(payload_dict)
    response = op_preview_schedule(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Preview schedule", response)
    return self._typed_result("Preview schedule", envelope, PreviewScheduleResponse)

  def dispose_schedule(
    self,
    graph_id: str,
    structure_id: str,
    disposal_date: str,
    memo: str | None = None,
    reason: str | None = None,
    sale_proceeds: int | None = None,
    proceeds_element_id: str | None = None,
    gain_loss_element_id: str | None = None,
    source: str = "manual",
  ) -> EventBlockEnvelope:
    """Dispose of a schedule asset — atomically truncates forward facts,
    drops the SumEquals rule, and posts a balanced disposal entry.

    Routes through ``create-event-block`` with
    ``event_type='asset_disposed'``. ``source`` defaults to ``"manual"``
    (user-initiated disposal); sync adapters override. ``memo`` and
    ``reason`` are optional; the server fills in its own defaults.
    """
    metadata: dict[str, Any] = {"schedule_id": structure_id}
    if memo is not None:
      metadata["memo"] = memo
    if reason is not None:
      metadata["reason"] = reason
    if sale_proceeds is not None:
      metadata["proceeds"] = sale_proceeds
    if proceeds_element_id is not None:
      metadata["proceeds_element_id"] = proceeds_element_id
    if gain_loss_element_id is not None:
      metadata["gain_loss_element_id"] = gain_loss_element_id
    body = self._build_event_block_request(
      event_type="asset_disposed",
      event_category="adjustment",
      occurred_at=disposal_date,
      metadata=metadata,
      source=source,
    )
    response = op_create_event_block(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Dispose schedule", response)
    return self._typed_result("Dispose schedule", envelope, EventBlockEnvelope)

  def evaluate_rules(
    self,
    graph_id: str,
    structure_id: str,
    fact_set_id: str | None = None,
    period_start: str | None = None,
    period_end: str | None = None,
    entity_id: str | None = None,
  ) -> EvaluateRulesResponse:
    """Evaluate taxonomy rules against facts in a structure.

    ``entity_id`` is the entity whose facts bind when no ``fact_set_id`` pins
    them; omitted, the group parent's.
    """
    body_dict: dict[str, Any] = {"structure_id": structure_id}
    if entity_id is not None:
      body_dict["entity_id"] = entity_id
    if fact_set_id is not None:
      body_dict["fact_set_id"] = fact_set_id
    if period_start is not None:
      body_dict["period_start"] = period_start
    if period_end is not None:
      body_dict["period_end"] = period_end
    request = EvaluateRulesRequest.from_dict(body_dict)
    response = op_evaluate_rules(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Evaluate rules", response)
    return self._typed_result("Evaluate rules", envelope, EvaluateRulesResponse)

  def compute_metrics(
    self,
    graph_id: str,
    body: dict[str, Any],
    *,
    idempotency_key: str | None = None,
  ) -> ComputeMetricsResponse:
    """Compute a metric block's ``Derive`` rules for a period, upserting
    the standing ``factset_type='metric'`` FactSet (one per structure +
    entity + period_end; re-running a period replaces its facts).

    Operands bind to the entity's most recent persisted report facts at
    ``period_end``. Unresolvable metrics come back in ``skipped`` with a
    reason rather than failing the run.

    ``body`` accepts the fields of
    :class:`robosystems_client.models.compute_metrics_request.ComputeMetricsRequest`:
    ``structure_id``, ``period_end``, plus optional ``period_start``,
    ``entity_id``, and ``scenario_id`` (pass a forecast block's structure
    id after compute-forecast to extend the metric series into its
    forward months).

    Supply ``idempotency_key`` to make the call safe to retry — replays
    within 24 hours return the same envelope.
    """
    request = ComputeMetricsRequest.from_dict(body)
    response = op_compute_metrics(
      graph_id=graph_id,
      body=request,
      client=self._get_client(),
      idempotency_key=idempotency_key if idempotency_key is not None else UNSET,
    )
    envelope = self._call_op("Compute metrics", response)
    return self._typed_result("Compute metrics", envelope, ComputeMetricsResponse)

  def update_schedule(
    self, graph_id: str, structure_id: str, body: dict[str, Any]
  ) -> InformationBlockEnvelope:
    """Update mutable fields on a schedule (name, entry_template, metadata)."""
    payload = UpdateScheduleRequest.from_dict({"structure_id": structure_id, **body})
    request = UpdateScheduleArm(block_type="schedule", payload=payload)
    response = op_update_information_block(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Update schedule", response)
    return self._typed_result("Update schedule", envelope, InformationBlockEnvelope)

  def delete_schedule(
    self, graph_id: str, structure_id: str
  ) -> DeleteInformationBlockResponse:
    """Permanently delete a schedule (cascades through facts + associations)."""
    payload = DeleteScheduleRequest.from_dict({"structure_id": structure_id})
    body = DeleteScheduleArm(block_type="schedule", payload=payload)
    response = op_delete_information_block(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Delete schedule", response)
    return self._typed_result(
      "Delete schedule",
      envelope,
      DeleteInformationBlockResponse,
      sentinel_on_empty=True,
    )

  def rebuild_schedule(
    self,
    graph_id: str,
    structure_id: str,
    *,
    idempotency_key: str | None = None,
    period_start: str | None = None,
    period_end: str | None = None,
    monthly_amount: int | None = None,
    entry_template: dict[str, Any] | None = None,
    schedule_metadata: dict[str, Any] | None = None,
  ) -> ScheduleCreatedResponse:
    """Rebuild a schedule in place — re-run the generator on an existing schedule.

    Atomic alternative to delete-then-recreate (which orphans pending
    obligations): preserves the structure id, element associations, and
    taxonomy; voids the old pending obligation chain; deletes the old
    facts + SumEquals rules; and regenerates fresh forward facts + a
    fresh obligation chain from the schedule's stored definition
    (``entry_template`` / ``schedule_metadata`` / ``monthly_amount`` /
    period bounds). The historical-vs-in-scope split is re-derived from
    the current fiscal calendar ``closed_through``, so a rebuild re-scopes
    the schedule to today's close state. Use this to pick up a fixed
    generator without orphaning obligations.

    It is also how an edit is saved while nothing has posted:
    ``period_start``, ``period_end``, ``monthly_amount``, ``entry_template``
    (replacing the stored one whole) and ``schedule_metadata`` (only the
    fields named) replace the stored definition before it regenerates, as
    the schedule's envelope reads them back (``artifact.mechanics``).
    Omitted fields keep their stored values. Refused once an entry has
    posted; :meth:`preview_schedule` with ``replaces_structure_id`` says
    which path an edit takes.

    Supply ``idempotency_key`` to make the call safe to retry — replays
    within 24 hours return the same envelope. Reusing the key with a
    different body returns HTTP 409.
    """
    body_dict: dict[str, Any] = {"structure_id": structure_id}
    if period_start is not None:
      body_dict["period_start"] = period_start
    if period_end is not None:
      body_dict["period_end"] = period_end
    if monthly_amount is not None:
      body_dict["monthly_amount"] = monthly_amount
    if entry_template is not None:
      body_dict["entry_template"] = entry_template
    if schedule_metadata is not None:
      body_dict["schedule_metadata"] = schedule_metadata
    body = RebuildScheduleRequest.from_dict(body_dict)
    response = op_rebuild_schedule(
      graph_id=graph_id,
      body=body,
      client=self._get_client(),
      idempotency_key=idempotency_key if idempotency_key is not None else UNSET,
    )
    envelope = self._call_op("Rebuild schedule", response)
    return self._typed_result("Rebuild schedule", envelope, ScheduleCreatedResponse)

  # ── Period close ────────────────────────────────────────────────────

  def get_period_close_status(
    self,
    graph_id: str,
    period_start: str,
    period_end: str,
    entity_id: str | None = None,
  ) -> PeriodCloseStatus | None:
    """Close status for all schedules in a fiscal period."""
    data = self._query(
      graph_id,
      GET_LEDGER_PERIOD_CLOSE_STATUS_GQL,
      {"periodStart": period_start, "periodEnd": period_end, "entityId": entity_id},
    )
    return GetLedgerPeriodCloseStatus.model_validate(data).period_close_status

  def list_period_drafts(
    self, graph_id: str, period: str, entity_id: str | None = None
  ) -> PeriodDrafts | None:
    """All draft entries in a period, fully expanded for review pre-close."""
    data = self._query(
      graph_id, GET_LEDGER_PERIOD_DRAFTS_GQL, {"period": period, "entityId": entity_id}
    )
    return GetLedgerPeriodDrafts.model_validate(data).period_drafts

  def create_closing_entry(
    self,
    graph_id: str,
    structure_id: str,
    posting_date: str,
    period_start: str,
    period_end: str,
    memo: str | None = None,
  ) -> EventBlockEnvelope:
    """Idempotently create (or refresh) a draft closing entry from a schedule.

    Routes through ``create-event-block`` with
    ``event_type='schedule_entry_due'`` — the underlying handler dispatches
    one of created / unchanged / regenerated / removed / skipped internally.
    Always emits ``source='schedule'`` since the event is schedule-driven
    by definition. Returns the EventBlockEnvelope.
    """
    metadata: dict[str, Any] = {
      "schedule_id": structure_id,
      "posting_date": posting_date,
      "period_start": period_start,
      "period_end": period_end,
    }
    if memo is not None:
      metadata["memo"] = memo
    body = self._build_event_block_request(
      event_type="schedule_entry_due",
      event_category="recognition",
      occurred_at=posting_date,
      source="schedule",
      metadata=metadata,
    )
    response = op_create_event_block(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Create closing entry", response)
    return self._typed_result("Create closing entry", envelope, EventBlockEnvelope)

  # ── Journal entries (native accounting writes) ──────────────────────

  def create_journal_entry(
    self,
    graph_id: str,
    *,
    posting_date: str,
    memo: str,
    line_items: list[dict[str, Any]],
    type: str = "standard",  # noqa: A002
    status: str = "draft",
    transaction_id: str | None = None,
    source: str = "manual",
    idempotency_key: str | None = None,
    entity_id: str | None = None,
    adjustment_kind: str | None = None,
    adjusts_entity_id: str | None = None,
    publish_to_source: bool | None = None,
    resolves_reconciling_items: list[str | dict[str, Any]] | None = None,
  ) -> EventBlockEnvelope:
    """Create a journal entry with balanced line items (DR=CR enforced).

    Routes through ``create-event-block`` with
    ``event_type='journal_entry_recorded'`` — the Python handler forwards
    to the internal journal-entry command.

    Defaults to ``status='draft'`` for ongoing writes. Pass
    ``status='posted'`` for historical data import where entries
    represent already-happened business events.

    ``source`` defaults to ``"manual"`` (user-initiated). Sync adapters
    (QuickBooks, Plaid, etc.) pass their adapter name so the underlying
    Event row records the correct origin.

    Supply ``idempotency_key`` to make the call safe to retry — replays
    within 24 hours return the same envelope. Reusing the key with a
    different body returns HTTP 409.

    ``entity_id`` names the entity whose books the entry goes into; omitted,
    the group parent's.

    ``adjustment_kind`` tags a consolidating entry in the group's
    consolidation entity (``elimination_intercompany``, ``manual``, ...), with
    ``adjusts_entity_id`` the entity whose figures it adjusts (required for
    every kind but ``manual``). Only that entity's books take one; the
    consolidation engine counts a tagged entry toward what it already holds,
    so an elimination posted by hand is not proposed again.

    A line dict may carry ``flow_qname``, the cash flow row its cash belongs
    to (a ``qname`` from ``get_flow_candidates``): only for a loan drawn or
    repaid, capital put in or taken out, an asset bought or sold. A flow on
    one side of the entry tags the untagged lines on the other; one that is
    not a row of the entity's statement is refused.

    ``publish_to_source`` overrides whether the entry is written back to the
    source it came from (``False`` keeps it local). ``resolves_reconciling_items``
    names the reconciling items it settles: event ids, or
    ``{"event_id", "expected_drift_detected_at"}`` from the preview.

    Returns the EventBlockEnvelope (event row fields).
    """
    metadata: dict[str, Any] = {
      "posting_date": posting_date,
      "memo": memo,
      "line_items": line_items,
      "type": type,
      "status": status,
    }
    if transaction_id is not None:
      metadata["transaction_id"] = transaction_id
    if adjustment_kind is not None:
      metadata["adjustment_kind"] = adjustment_kind
    if adjusts_entity_id is not None:
      metadata["adjusts_entity_id"] = adjusts_entity_id
    if publish_to_source is not None:
      metadata["publish_to_source"] = publish_to_source
    if resolves_reconciling_items is not None:
      metadata["resolves_reconciling_items"] = resolves_reconciling_items
    body = self._build_event_block_request(
      event_type="journal_entry_recorded",
      event_category="adjustment",
      occurred_at=posting_date,
      metadata=metadata,
      source=source,
    )
    if entity_id is not None:
      body.entity_id = entity_id
    response = op_create_event_block(
      graph_id=graph_id,
      body=body,
      client=self._get_client(),
      idempotency_key=idempotency_key if idempotency_key is not None else UNSET,
    )
    envelope = self._call_op("Create journal entry", response)
    return self._typed_result("Create journal entry", envelope, EventBlockEnvelope)

  def update_journal_entry(
    self, graph_id: str, body: dict[str, Any]
  ) -> JournalEntryResponse:
    """Update a draft journal entry, or re-tag any entry's flows.

    ``line_flows`` (``[{"line_id", "flow_qname"}]``) sets the cash flow row
    of the named lines in place, on a posted entry too, closed month
    included, since a flow moves no balance; the lines on the other side of
    the entry follow. It is the only change a posted entry accepts.
    """
    request = UpdateJournalEntryRequest.from_dict(body)
    response = op_update_journal_entry(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Update journal entry", response)
    return self._typed_result("Update journal entry", envelope, JournalEntryResponse)

  def delete_journal_entry(self, graph_id: str, entry_id: str) -> DeleteResult:
    """Hard-delete a draft journal entry. Posted entries must be reversed."""
    body = DeleteJournalEntryRequest(entry_id=entry_id)
    response = op_delete_journal_entry(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Delete journal entry", response)
    return self._typed_result(
      "Delete journal entry", envelope, DeleteResult, sentinel_on_empty=True
    )

  def reverse_journal_entry(
    self,
    graph_id: str,
    entry_id: str,
    posting_date: str | None = None,
    memo: str | None = None,
    reason: str | None = None,
    source: str = "manual",
  ) -> EventBlockEnvelope:
    """Reverse a posted journal entry (creates offsetting entry, marks original as reversed).

    Routes through ``create-event-block`` with
    ``event_type='journal_entry_reversed'``. Returns the EventBlockEnvelope.
    ``source`` defaults to ``"manual"`` — sync adapters override.
    """
    metadata: dict[str, Any] = {"entry_id": entry_id}
    if posting_date is not None:
      metadata["posting_date"] = posting_date
    if memo is not None:
      metadata["memo"] = memo
    if reason is not None:
      metadata["reason"] = reason
    occurred_at = posting_date or datetime.date.today().isoformat()
    body = self._build_event_block_request(
      event_type="journal_entry_reversed",
      event_category="adjustment",
      occurred_at=occurred_at,
      metadata=metadata,
      source=source,
    )
    response = op_create_event_block(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Reverse journal entry", response)
    return self._typed_result("Reverse journal entry", envelope, EventBlockEnvelope)

  def record_opening_balance(
    self,
    graph_id: str,
    *,
    balances: list[dict[str, Any]],
    equity_element_id: str | None = None,
    memo: str | None = None,
    entity_id: str | None = None,
  ) -> JournalEntryResponse:
    """Record the balance sheet an entity's books start from.

    ``balances`` is one ``{"element_id", "debit_amount", "credit_amount"}``
    per balance-sheet account, in cents, in the account's normal direction.
    It posts as one ``opening`` entry dated the day before the first fiscal
    month, so every month's opening balances include it and no month's
    activity does. ``equity_element_id`` (usually Opening Balance Equity)
    takes any difference between debits and credits; unbalanced balances
    without one are refused. Recording again replaces the entry until the
    entity's first close. ``entity_id`` names the entity; omitted, the group
    parent.
    """
    body = RecordOpeningBalanceRequest(
      balances=[OpeningBalanceInput.from_dict(b) for b in balances],
      entity_id=entity_id if entity_id is not None else UNSET,
      equity_element_id=(equity_element_id if equity_element_id is not None else UNSET),
      memo=memo if memo is not None else UNSET,
    )
    response = op_record_opening_balance(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Record opening balance", response)
    return self._typed_result("Record opening balance", envelope, JournalEntryResponse)

  def propose_consolidation_entries(
    self, graph_id: str, period: str
  ) -> ProposeConsolidationEntriesResponse:
    """Draft a month's consolidating entries in the group's consolidation
    entity, replacing the drafts the engine wrote for it before; the
    consolidation entity's close posts them. ``period`` is ``YYYY-MM``. A
    residual or a disagreement comes back beside the drafts, never plugged;
    a closed month comes back ``closed``, with nothing written.
    """
    response = op_propose_consolidation_entries(
      graph_id=graph_id,
      body=ProposeConsolidationEntriesRequest(period=period),
      client=self._get_client(),
    )
    envelope = self._call_op("Propose consolidation entries", response)
    return self._typed_result(
      "Propose consolidation entries", envelope, ProposeConsolidationEntriesResponse
    )

  def set_allocation_override(
    self,
    graph_id: str,
    *,
    entity_id: str,
    period: str,
    amount: int | None = None,
    percentage: float | None = None,
    basis: str | None = None,
    clear: bool = False,
  ) -> AllocationOverrideResponse:
    """Set the outside owners' share of a member's result for one month in
    place of the pro-rata share: ``amount`` in cents (negative for a share
    of a loss) or ``percentage`` of the month's result, with the ``basis``.
    ``clear=True`` removes it. Only for a member consolidated in full.
    """
    body = SetAllocationOverrideRequest(
      entity_id=entity_id,
      period=period,
      amount=amount if amount is not None else UNSET,
      percentage=percentage if percentage is not None else UNSET,
      basis=basis if basis is not None else UNSET,
      clear=clear,
    )
    response = op_set_allocation_override(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Set allocation override", response)
    return self._typed_result(
      "Set allocation override", envelope, AllocationOverrideResponse
    )

  def get_allocation_share(
    self, graph_id: str, entity_id: str, period: str
  ) -> AllocationShare | None:
    """The outside owners' share of a member's result for ``period``
    (``YYYY-MM``), in cents: the pro-rata figure, the override if one is set,
    and the share the consolidating entries use (``effective_amount``)."""
    data = self._query(
      graph_id,
      GET_LEDGER_ALLOCATION_SHARE_GQL,
      {"entityId": entity_id, "period": period},
    )
    return GetLedgerAllocationShare.model_validate(data).allocation_share

  def list_allocation_overrides(
    self, graph_id: str, entity_id: str
  ) -> list[AllocationOverride]:
    """Every month a member's allocation override is set for, oldest first."""
    data = self._query(
      graph_id, LIST_LEDGER_ALLOCATION_OVERRIDES_GQL, {"entityId": entity_id}
    )
    listed = ListLedgerAllocationOverrides.model_validate(data).allocation_overrides
    return list(listed.overrides) if listed else []

  def record_acquisition(
    self,
    graph_id: str,
    *,
    entity_id: str,
    consideration: int,
    basis: str,
    nci_fair_value: int | None = None,
    allocations: list[dict] | None = None,
    confirm_bargain_purchase: bool = False,
  ) -> AcquisitionResponse:
    """Record a member the parent bought from its owners: the
    ``consideration`` paid the sellers in cents, with the ``basis``, and
    optionally the outside owners' fair value and fair-value step-ups
    (``allocations``, each ``{"concept": qname, "amount": cents}``). Writes a
    draft in the consolidation entity that its close posts; a bargain
    purchase needs ``confirm_bargain_purchase``."""
    body = RecordAcquisitionRequest(
      entity_id=entity_id,
      consideration=consideration,
      basis=basis,
      nci_fair_value=nci_fair_value if nci_fair_value is not None else UNSET,
      allocations=[AcquisitionAllocation.from_dict(a) for a in allocations or []],
      confirm_bargain_purchase=confirm_bargain_purchase,
    )
    response = op_record_acquisition(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Record acquisition", response)
    return self._typed_result("Record acquisition", envelope, AcquisitionResponse)

  def record_ownership_change(
    self,
    graph_id: str,
    *,
    entity_id: str,
    period: str,
    ownership_pct: float,
    consideration: int,
    basis: str,
  ) -> OwnershipChangeResponse:
    """Record the parent buying more of a member from its outside owners,
    staying on full consolidation: the share it holds from ``period``
    (``YYYY-MM``) and the price paid in cents, with the ``basis``. Sets the
    member's share from that month and writes a draft in the consolidation
    entity that its close posts — an equity transaction under ASC 810."""
    body = RecordOwnershipChangeRequest(
      entity_id=entity_id,
      period=period,
      ownership_pct=ownership_pct,
      consideration=consideration,
      basis=basis,
    )
    response = op_record_ownership_change(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Record ownership change", response)
    return self._typed_result(
      "Record ownership change", envelope, OwnershipChangeResponse
    )

  def record_deconsolidation(
    self,
    graph_id: str,
    *,
    entity_id: str,
    consideration: int,
    basis: str,
  ) -> DeconsolidationResponse:
    """Record a member's leaving the group once ``left_on`` is set on it:
    what the parent received for its shares in cents (0 for a dissolution)
    and the ``basis``. Writes a draft in the consolidation entity, dated the
    first day of the month after the member's last, that its close posts:
    what the entity still held for the member is taken off, a member in full
    has its results put back into the group's equity, and the difference is
    the gain or loss on its leaving — the group's adjustment to the parent's
    own gain (ASC 810)."""
    body = RecordDeconsolidationRequest(
      entity_id=entity_id, consideration=consideration, basis=basis
    )
    response = op_record_deconsolidation(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Record deconsolidation", response)
    return self._typed_result(
      "Record deconsolidation", envelope, DeconsolidationResponse
    )

  # ── Event blocks (generic preview + status transitions) ──────────────

  def create_event_block(
    self,
    graph_id: str,
    body: dict[str, Any],
    idempotency_key: str | None = None,
  ) -> EventBlockEnvelope:
    """Create an event block directly from a dict.

    Use for support-class events (``event_class='support'``) with categories
    ``approval``, ``control``, ``reconciliation``, or ``inquiry``, which
    are not covered by the specialized helpers. Economic events should
    generally go through ``create_journal_entry``, ``create_closing_entry``,
    etc., but this method works for those too.
    """
    request = CreateEventBlockRequest.from_dict(body)
    response = op_create_event_block(
      graph_id=graph_id,
      body=request,
      client=self._get_client(),
      idempotency_key=idempotency_key if idempotency_key is not None else UNSET,
    )
    envelope = self._call_op("Create event block", response)
    return self._typed_result("Create event block", envelope, EventBlockEnvelope)

  def preview_event_block(
    self,
    graph_id: str,
    body: dict[str, Any],
  ) -> PreviewEventBlockResponse:
    """Dry-run an event block — resolve handler, evaluate metadata, return
    the planned GL rows without writing anything.

    Companion to ``create_journal_entry`` / ``reverse_journal_entry`` /
    ``create_closing_entry`` / ``dispose_schedule``: pass the same body
    those methods would build (a ``CreateEventBlockRequest`` shape) and
    inspect what the handler would do.
    """
    request = CreateEventBlockRequest.from_dict(body)
    response = op_preview_event_block(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Preview event block", response)
    return self._typed_result(
      "Preview event block", envelope, PreviewEventBlockResponse
    )

  def update_event_block(
    self,
    graph_id: str,
    body: dict[str, Any],
  ) -> EventBlockEnvelope:
    """Apply a status transition and/or field corrections to an event block.

    Use for moving an event along its lifecycle (``transition_to``: a bank
    line goes ``captured`` → ``classified`` → ``committed``, and the commit
    fires its handler), voiding, superseding (correction chains), or
    patching ``description``, ``effective_at``, ``due_date``,
    ``metadata_patch`` (merged into the existing metadata),
    ``obligated_by_event_id``, ``discharges_event_id``,
    ``discharge_allocations`` or ``document_id``. A retraction is refused
    once the event's ledger rows have posted; reverse the entries instead.
    """
    request = UpdateEventBlockRequest.from_dict(body)
    response = op_update_event_block(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Update event block", response)
    return self._typed_result("Update event block", envelope, EventBlockEnvelope)

  # ── Agents (REA counterparties) ───────────────────────────────────────

  def create_agent(
    self,
    graph_id: str,
    body: dict[str, Any],
    idempotency_key: str | None = None,
  ) -> LedgerAgentResponse:
    """Create an agent — REA counterparty (customer, vendor, employee, etc.)
    referenced by event blocks via ``agent_id``.

    ``(source, external_id)`` is unique when ``external_id`` is provided,
    so external-source ingestion is idempotent at the DB level.
    """
    request = CreateAgentRequest.from_dict(body)
    response = op_create_agent(
      graph_id=graph_id,
      body=request,
      client=self._get_client(),
      idempotency_key=idempotency_key if idempotency_key is not None else UNSET,
    )
    envelope = self._call_op("Create agent", response)
    return self._typed_result("Create agent", envelope, LedgerAgentResponse)

  def update_agent(
    self,
    graph_id: str,
    body: dict[str, Any],
  ) -> LedgerAgentResponse:
    """Update an agent. ``metadata_patch`` is a partial merge into existing
    metadata; all other fields replace. ``classification_element_id`` sets
    the account its bank lines are suggested (an empty string clears it) and
    ``classification_mode="always_ask"`` stops suggesting one; its open lines
    are re-suggested at once. Each entity keeps its own default:
    ``classification_entity_id`` names the one these are for, omitted the
    group parent.
    """
    request = UpdateAgentRequest.from_dict(body)
    response = op_update_agent(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Update agent", response)
    return self._typed_result("Update agent", envelope, LedgerAgentResponse)

  def learn_classification_defaults(
    self, graph_id: str, *, dry_run: bool = False
  ) -> LearnClassificationDefaultsResponse:
    """Give each counterparty with committed bank lines and no default the
    account most of its lines went to, and re-suggest its open lines. Run
    once on books classified before defaults were learned; ``dry_run``
    reports without writing."""
    response = op_learn_classification_defaults(
      graph_id=graph_id,
      body=LearnClassificationDefaultsRequest(dry_run=dry_run),
      client=self._get_client(),
    )
    envelope = self._call_op("Learn classification defaults", response)
    return self._typed_result(
      "Learn classification defaults", envelope, LearnClassificationDefaultsResponse
    )

  def accept_suggestions(
    self, graph_id: str, body: dict[str, Any] | None = None
  ) -> AcceptSuggestionsResponse:
    """Take the suggestion on every open bank line the filters select, oldest
    first, through the same update a single line goes through; ``commit``
    posts them too. ``body`` takes the filters (``source``, ``agent_id``,
    ``suggestion_source`` — ``agent_default`` for the learned ones — a date
    range as ``occurred_from`` / ``occurred_to``, or explicit ``event_ids``),
    ``entity_id``, ``commit``, ``dry_run`` and ``limit``. A line that cannot
    be taken comes back ``skipped`` with its reason, never forced; the
    result carries the counts, ``truncated``, and every line looked at.
    """
    request = _closed_request(AcceptSuggestionsRequest, body or {})
    response = op_accept_suggestions(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Accept suggestions", response)
    return self._typed_result("Accept suggestions", envelope, AcceptSuggestionsResponse)

  def get_classification_stats(
    self, graph_id: str, period: str, *, entity_id: str | None = None
  ) -> ClassificationStatsClassificationStats | None:
    """How one month's bank lines were classified, per suggestion source:
    taken as suggested, overridden, split, or chosen with no suggestion to
    take, and the share that needed a person's choice. ``period`` is
    ``YYYY-MM`` over the lines' own dates; ``entity_id`` defaults to the
    group parent. Lines posted before outcomes were recorded are
    ``unstamped``, outside the share. ``None`` when the ledger is not
    initialized.
    """
    data = self._query(
      graph_id, CLASSIFICATION_STATS_GQL, {"period": period, "entityId": entity_id}
    )
    return ClassificationStats.model_validate(data).classification_stats

  # ── Receivables and payables ──────────────────────────────────────────

  def get_aged_balances(
    self,
    graph_id: str,
    kind: Literal["receivables", "payables"],
    *,
    as_of: str | None = None,
    entity_id: str | None = None,
    scope: Literal["entity", "group"] = "entity",
  ) -> AgedReceivablesAgedReceivables | AgedPayablesAgedPayables:
    """Receivables or payables aged at a date (``as_of``, ``YYYY-MM-DD``,
    default today on the server): totals by days past due, a row per
    counterparty, and each entity's open items tied out to its receivables
    or payables account (``difference_cents``, never plugged). ``scope`` is
    ``entity`` (one entity's books, ``entity_id`` default the group parent)
    or ``group`` (the parent and its members consolidated in full, with what
    they owe each other in ``intercompany`` and ``pairs``). An item with no
    due date of its own is due on receipt and counted in
    ``defaulted_due_date_count``. Both kinds return the same fields.
    """
    variables = {"asOf": as_of, "entityId": entity_id, "scope": scope}
    if kind == "receivables":
      data = self._query(graph_id, AGED_RECEIVABLES_GQL, variables)
      return AgedReceivables.model_validate(data).aged_receivables
    data = self._query(graph_id, AGED_PAYABLES_GQL, variables)
    return AgedPayables.model_validate(data).aged_payables

  def get_open_items_for_agent(
    self,
    graph_id: str,
    agent_id: str,
    kind: Literal["receivables", "payables"],
    *,
    as_of: str | None = None,
    entity_id: str | None = None,
  ) -> list[OpenItemsForAgentOpenItemsForAgent]:
    """One counterparty's open invoices (``receivables``) or bills
    (``payables``) at a date, oldest first, each with its due date, days
    past due and bucket: the drill from an aged row into its documents.
    """
    data = self._query(
      graph_id,
      OPEN_ITEMS_FOR_AGENT_GQL,
      {"agentId": agent_id, "kind": kind, "asOf": as_of, "entityId": entity_id},
    )
    return list(OpenItemsForAgent.model_validate(data).open_items_for_agent)

  def get_discharge_candidates(
    self, graph_id: str, event_id: str
  ) -> DischargeCandidatesDischargeCandidates | None:
    """The open invoices or bills a payment or bank line may settle: its own
    entity's and counterparty's, open at its date, an exact amount match
    first, then the oldest due date. ``classified_to_control`` says the line
    went to a receivables or payables account, where a pick is expected.
    Record the choice with ``discharge_allocations`` on
    ``update_event_block``; nothing settles without one. ``None`` when there
    is no such event.
    """
    data = self._query(graph_id, DISCHARGE_CANDIDATES_GQL, {"eventId": event_id})
    return DischargeCandidates.model_validate(data).discharge_candidates

  # ── Event handlers (DSL handler registry) ────────────────────────────

  def list_event_handlers(
    self,
    graph_id: str,
    event_type: str | None = None,
    is_active: bool | None = None,
    awaiting_approval: bool | None = None,
    limit: int = 100,
    offset: int = 0,
  ) -> EventHandlersPage | None:
    """The graph's event handlers, highest priority first, active or not.

    ``awaiting_approval=True`` narrows to an AI client's suggestions that no
    person has approved (they take no part in matching until one does);
    ``False`` to everything else.
    """
    data = self._query(
      graph_id,
      LIST_LEDGER_EVENT_HANDLERS_GQL,
      {
        "eventType": event_type,
        "isActive": is_active,
        "awaitingApproval": awaiting_approval,
        "limit": limit,
        "offset": offset,
      },
    )
    return ListLedgerEventHandlers.model_validate(data).event_handlers

  def get_event_handler(self, graph_id: str, handler_id: str) -> EventHandler | None:
    """One event handler by id, or ``None``."""
    data = self._query(graph_id, GET_LEDGER_EVENT_HANDLER_GQL, {"id": handler_id})
    return GetLedgerEventHandler.model_validate(data).event_handler

  def create_event_handler(
    self,
    graph_id: str,
    body: dict[str, Any],
  ) -> EventHandlerResponse:
    """Register a tenant-configurable event handler — DSL row in the
    ``event_handlers`` table that drives ``create-event-block`` for event
    types not covered by a Python handler.
    """
    request = CreateEventHandlerRequest.from_dict(body)
    response = op_create_event_handler(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Create event handler", response)
    return self._typed_result("Create event handler", envelope, EventHandlerResponse)

  def update_event_handler(
    self,
    graph_id: str,
    body: dict[str, Any],
  ) -> EventHandlerResponse:
    """Update a registered event handler. Pass ``approve=True`` with
    ``expected_updated_at`` (the handler's ``updated_at`` as the person saw it)
    to flip an AI-suggested handler from unapproved to active; the API answers
    409 if it changed since.
    """
    request = UpdateEventHandlerRequest.from_dict(body)
    response = op_update_event_handler(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Update event handler", response)
    return self._typed_result("Update event handler", envelope, EventHandlerResponse)

  # ── Financial statements ─────────────────────────────────────────────

  def live_financial_statement(
    self,
    graph_id: str,
    body: dict[str, Any],
  ) -> LiveFinancialStatementResponse:
    """Live financial statement — read from the ledger itself (the
    extensions database, not the graph) for an explicit period window or a
    fiscal year, without a persisted Report row. Useful for ad-hoc previews
    and dashboards.

    ``body`` takes the fields of
    :class:`~robosystems_client.models.live_financial_statement_request.LiveFinancialStatementRequest`.
    ``scope`` is ``entity`` (the default: one entity's books), ``combined``
    or ``consolidated`` (both read on the group parent: every member
    consolidated in full summed, and ``consolidated`` adds the consolidation
    entity's adjustments). ``consolidated: True`` is the older spelling of
    ``scope: "consolidated"``; ``scope`` wins when both are given.
    ``dimension`` slices an income statement by a management dimension, and
    ``include_sources`` adds the accounts behind each figure.
    """
    request = LiveFinancialStatementRequest.from_dict(body)
    response = op_live_financial_statement(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Live financial statement", response)
    return self._typed_result(
      "Live financial statement", envelope, LiveFinancialStatementResponse
    )

  def consolidation_worksheet(
    self,
    graph_id: str,
    body: dict[str, Any],
  ) -> ConsolidationWorksheetResponse:
    """The group's statement for one window, read from the ledger, with the
    entity as the column:
    each member consolidated in full, their combined sum, the consolidation
    entity's adjustments, the consolidated total, and each equity-method or
    cost member beside the sum. Read on the group parent.
    """
    request = ConsolidationWorksheetRequest.from_dict(body)
    response = op_consolidation_worksheet(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Consolidation worksheet", response)
    return self._typed_result(
      "Consolidation worksheet", envelope, ConsolidationWorksheetResponse
    )

  def preview_consolidation_entries(
    self, graph_id: str, period: str
  ) -> PreviewConsolidationEntriesResponse:
    """The consolidating entries a group's month needs, computed from the
    books and posting nothing: each kind and member brought to its month-end
    balance, less what the consolidation entity already holds. ``period`` is
    ``YYYY-MM``.
    """
    response = op_preview_consolidation_entries(
      graph_id=graph_id,
      body=PreviewConsolidationEntriesRequest(period=period),
      client=self._get_client(),
    )
    envelope = self._call_op("Preview consolidation entries", response)
    return self._typed_result(
      "Preview consolidation entries", envelope, PreviewConsolidationEntriesResponse
    )

  def financial_statement_analysis(
    self,
    graph_id: str,
    body: dict[str, Any],
  ) -> FinancialStatementAnalysisResponse:
    """Run a financial statement analysis against an existing report. A
    graph read (LadybugDB), so a tenant's figures are as of its last
    materialization.

    On shared-repo graphs (e.g. SEC), ``ticker`` is required; on tenant
    graphs it's ignored. Either pass an explicit ``report_id`` or let the
    server auto-resolve via ``fiscal_year`` + ``period_type``.
    """
    request = FinancialStatementAnalysisRequest.from_dict(body)
    response = op_financial_statement_analysis(
      graph_id=graph_id, body=request, client=self._get_client()
    )
    envelope = self._call_op("Financial statement analysis", response)
    return self._typed_result(
      "Financial statement analysis", envelope, FinancialStatementAnalysisResponse
    )

  # ── Fact grid (graph-backed analytical query) ─────────────────────

  def build_fact_grid(self, graph_id: str, request: dict[str, Any]) -> ViewResponse:
    """Build a multi-dimensional fact grid against the graph schema.

    This is a graph-database *read* dispatched through the operation
    surface — it runs against LadybugDB (not the extensions OLTP
    database) and returns a deduplicated pivot table of XBRL facts.
    The same operation works for roboledger tenant graphs (after
    materialization) and for the SEC shared repository, which uses the
    same hypercube schema.

    ``request`` accepts any fields of
    ``robosystems_client.models.create_view_request.CreateViewRequest``:
    ``elements`` (qnames), ``canonical_concepts``, ``periods``,
    ``entity``, ``entities``, ``form``, ``fiscal_year``, ``fiscal_period``,
    ``period_type``, ``include_summary``, ``limit``, ``view_config``. The legacy
    model name ``CreateViewRequest`` is a holdover from when fact grids
    were exposed under a ``/views`` route; the shape is unchanged.
    """
    body = CreateViewRequest.from_dict(request)
    response = op_build_fact_grid(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Build fact grid", response)
    return self._typed_result("Build fact grid", envelope, ViewResponse)

  # ── Closing book ───────────────────────────────────────────────────

  def get_closing_book_structures(
    self, graph_id: str, entity_id: str | None = None
  ) -> ClosingBookStructures | None:
    """Grouped closing book structures for the close-screen sidebar."""
    data = self._query(
      graph_id, GET_LEDGER_CLOSING_BOOK_STRUCTURES_GQL, self._scope(entity_id)
    )
    return GetLedgerClosingBookStructures.model_validate(data).closing_book_structures

  # ── Fiscal Calendar ────────────────────────────────────────────────

  def get_fiscal_calendar(
    self, graph_id: str, entity_id: str | None = None
  ) -> FiscalCalendar | None:
    """Current fiscal calendar state — pointers, gap, closeable status — for
    the group parent, or for the entity ``entity_id`` names."""
    data = self._query(graph_id, GET_LEDGER_FISCAL_CALENDAR_GQL, self._scope(entity_id))
    return GetLedgerFiscalCalendar.model_validate(data).fiscal_calendar

  def initialize_ledger(
    self,
    graph_id: str,
    *,
    entity_id: str | None = None,
    closed_through: str | None = None,
    fiscal_year_start_month: int | None = None,
    earliest_data_period: str | None = None,
    auto_seed_schedules: bool | None = None,
    note: str | None = None,
  ) -> InitializeLedgerResponse:
    """One-time setup of an entity's fiscal calendar: creates it, seeds its
    months from ``earliest_data_period`` (default 24 months back) through
    the current month, and marks those on or before ``closed_through`` as
    closed. A second call is refused (409). ``entity_id`` omitted means the
    group parent."""
    body = InitializeLedgerRequest(
      entity_id=entity_id if entity_id is not None else UNSET,
      closed_through=closed_through if closed_through is not None else UNSET,
      fiscal_year_start_month=(
        fiscal_year_start_month if fiscal_year_start_month is not None else UNSET
      ),
      earliest_data_period=(
        earliest_data_period if earliest_data_period is not None else UNSET
      ),
      auto_seed_schedules=(
        auto_seed_schedules if auto_seed_schedules is not None else UNSET
      ),
      note=note if note is not None else UNSET,
    )
    response = op_initialize_ledger(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Initialize ledger", response)
    return self._typed_result("Initialize ledger", envelope, InitializeLedgerResponse)

  def list_industries(self, graph_id: str) -> list[Industry]:
    """The industry classification an entity's ``industry`` is chosen from.

    Every node, parents before children; the same list for every graph. Pass
    a node's ``id`` as ``industry`` to `create_entity` or `update_entity`, at
    any level. An unknown value is refused with the closest ids.
    """
    data = self._query(graph_id, LIST_INDUSTRIES_GQL)
    return ListIndustries.model_validate(data).industries

  # ── Chart of accounts ───────────────────────────────────────────────────

  def list_chart_templates(self, graph_id: str) -> list[ChartTemplate]:
    """Shipped chart-of-accounts templates for `initialize_chart_of_accounts`."""
    data = self._query(graph_id, LIST_CHART_TEMPLATES_GQL)
    return ListChartTemplates.model_validate(data).chart_templates

  def initialize_chart_of_accounts(
    self,
    graph_id: str,
    template: InitializeChartOfAccountsRequestTemplate | str,
    *,
    entity_id: str | None = None,
    entity_type: str | None = None,
    name: str | None = None,
  ) -> InitializeChartOfAccountsResponse:
    """One-time chart of accounts from a shipped template — the fresh-company
    path to native books.

    ``template`` is one of `list_chart_templates`: ``saas``, ``services``,
    ``product``, or ``consolidation`` (a group's consolidation entity: the
    eliminations and noncontrolling-interest rows, never an operating
    company's chart). Each entity keeps its own chart; ``entity_id`` names
    the one to give a chart to, omitted the group parent. Refused (409)
    when that entity already has one — a QuickBooks-synced tenant never
    needs this. ``entity_type`` (corporation / llc / partnership) picks the
    equity mapping; it defaults to the graph's primary entity, then
    corporation.
    """
    body = InitializeChartOfAccountsRequest(
      template=InitializeChartOfAccountsRequestTemplate(template),
      entity_id=entity_id if entity_id is not None else UNSET,
      # A raw string serializes as is, so a legal form this client does not
      # know yet still reaches the server.
      entity_type=(
        cast(InitializeChartOfAccountsRequestEntityTypeType0, entity_type)
        if entity_type is not None
        else UNSET
      ),
      name=name if name is not None else UNSET,
    )
    response = op_initialize_chart_of_accounts(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Initialize chart of accounts", response)
    return self._typed_result(
      "Initialize chart of accounts", envelope, InitializeChartOfAccountsResponse
    )

  def set_close_target(
    self,
    graph_id: str,
    period: str,
    note: str | None = None,
    *,
    entity_id: str | None = None,
  ) -> FiscalCalendarResponse:
    """Set the user-controlled close target (YYYY-MM)."""
    body = SetCloseTargetOperation(
      period=period,
      note=note if note is not None else UNSET,
      entity_id=entity_id if entity_id is not None else UNSET,
    )
    response = op_set_close_target(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Set close target", response)
    return self._typed_result("Set close target", envelope, FiscalCalendarResponse)

  def change_calendar_start(
    self,
    graph_id: str,
    first_open_period: str,
    note: str | None = None,
    *,
    entity_id: str | None = None,
  ) -> ChangeCalendarStartResponse:
    """Move the calendar's first open month (YYYY-MM), allowed only until the
    entity's first close. Earlier opens months back to it; later removes the
    leading months, refused while they hold any entry."""
    body = ChangeCalendarStartRequest(
      first_open_period=first_open_period,
      note=note if note is not None else UNSET,
      entity_id=entity_id if entity_id is not None else UNSET,
    )
    response = op_change_calendar_start(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Change calendar start", response)
    return self._typed_result(
      "Change calendar start", envelope, ChangeCalendarStartResponse
    )

  def close_period(
    self,
    graph_id: str,
    period: str,
    note: str | None = None,
    allow_stale_sync: bool | None = None,
    allow_unreconciled_accounts: bool | None = None,
    allow_stranded_obligations: bool | None = None,
    allow_reconciling_items: bool | None = None,
    allow_unposted_source_events: bool | None = None,
    entity_id: str | None = None,
    allow_unexplained_residuals: bool | None = None,
    allow_held_bank_lines: bool | None = None,
    allow_schedule_mismatches: bool | None = None,
  ) -> ClosePeriodResponse:
    """Close a fiscal period — the final commit action — on the group parent,
    or on the entity ``entity_id`` names. Each entity closes on its own.

    Each ``allow_*`` flag closes despite one blocker and is recorded in the
    close audit note; prefer clearing the blocker. ``period`` must be the
    month after ``closed_through``: periods close in order.

    - ``allow_stale_sync``: the source system's data for the period is not
      known to be current (sync the connection first).
    - ``allow_unreconciled_accounts``: a reconciliation the close waits on
      is not reconciled for the period (`refresh_reconciliations`). Also
      lifts a schedule difference.
    - ``allow_schedule_mismatches``: an account differs from what its
      schedules say (a balance that predates them, say). Lifts that alone;
      every reconciliation is still required.
    - ``allow_stranded_obligations``: matured obligations that were never
      drafted (`promote_obligations`).
    - ``allow_reconciling_items``: posted events whose source payload
      changed afterwards (`resolve_reconciling_item`).
    - ``allow_unposted_source_events``: source events dated in the period
      that were never committed, and cannot post into it once it closes.
    - ``allow_unexplained_residuals``: on the consolidation entity, whose
      close is the group's, a residual or intercompany disagreement left
      unexplained; its difference stays in the consolidated statements.
    - ``allow_held_bank_lines``: bank lines a sync held out of an earlier,
      closed month; each is recorded as decided and none posts. Reopening
      that month gives them back instead.
    """

    def flag(value: bool | None) -> bool | Unset:
      return value if value is not None else UNSET

    body = ClosePeriodOperation(
      period=period,
      entity_id=entity_id if entity_id is not None else UNSET,
      note=note if note is not None else UNSET,
      allow_stale_sync=flag(allow_stale_sync),
      allow_unreconciled_accounts=flag(allow_unreconciled_accounts),
      allow_stranded_obligations=flag(allow_stranded_obligations),
      allow_reconciling_items=flag(allow_reconciling_items),
      allow_unposted_source_events=flag(allow_unposted_source_events),
      allow_unexplained_residuals=flag(allow_unexplained_residuals),
      allow_held_bank_lines=flag(allow_held_bank_lines),
      allow_schedule_mismatches=flag(allow_schedule_mismatches),
    )
    response = op_close_period(graph_id=graph_id, body=body, client=self._get_client())
    envelope = self._call_op("Close period", response)
    return self._typed_result("Close period", envelope, ClosePeriodResponse)

  def reopen_period(
    self,
    graph_id: str,
    period: str,
    reason: str,
    note: str | None = None,
    *,
    entity_id: str | None = None,
  ) -> FiscalCalendarResponse:
    """Reopen a closed fiscal period. Requires a reason for the audit log.
    Only the latest closed period can be reopened, which moves
    ``closed_through`` back one month; reach an earlier one by reopening
    the later ones first."""
    body = ReopenPeriodOperation(
      period=period,
      reason=reason,
      note=note if note is not None else UNSET,
      entity_id=entity_id if entity_id is not None else UNSET,
    )
    response = op_reopen_period(graph_id=graph_id, body=body, client=self._get_client())
    envelope = self._call_op("Reopen period", response)
    return self._typed_result("Reopen period", envelope, FiscalCalendarResponse)

  def promote_obligations(
    self, graph_id: str, *, dispatch_handlers: bool | None = None
  ) -> PromoteObligationsResponse:
    """Draft the closing entry of every matured schedule obligation,
    including ones promoted earlier and never drafted. The drafts post when
    the period closes. Safe to repeat.

    ``dispatch_handlers=False`` only flips the status and drafts nothing,
    which leaves the obligations stranded; the server default drafts.
    """
    body = PromoteObligationsRequest(
      dispatch_handlers=(dispatch_handlers if dispatch_handlers is not None else UNSET)
    )
    response = op_promote_obligations(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Promote obligations", response)
    return self._typed_result(
      "Promote obligations", envelope, PromoteObligationsResponse
    )

  # ── Reconciling items ───────────────────────────────────────────────

  def preview_reconciling_item(
    self, graph_id: str, event_id: str
  ) -> ReconcilingItemPlan:
    """What changed on a reconciling item (a posted event whose source
    payload changed afterwards) and what each treatment would do. Writes
    nothing. List the items with ``list_event_blocks(is_reconciling_item=True)``.
    """
    body = PreviewReconcilingItemRequest(event_id=event_id)
    response = op_preview_reconciling_item(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Preview reconciling item", response)
    return self._typed_result("Preview reconciling item", envelope, ReconcilingItemPlan)

  def resolve_reconciling_item(
    self,
    graph_id: str,
    event_id: str,
    *,
    disposition: str | None = None,
    posting_date: str | datetime.date | None = None,
    status: str | None = None,
    note: str | None = None,
    reference_event_id: str | None = None,
    expected_drift_detected_at: str | datetime.datetime | None = None,
  ) -> ResolveReconcilingItemResponse:
    """Decide one reconciling item.

    ``disposition`` is ``restate`` (rebuild the affected months),
    ``catch_up`` (an entry in the open period) or ``acknowledge`` (handled
    elsewhere; ``note`` is required). Omit it to take the default the
    preview reports. ``posting_date`` and ``status`` (``draft`` or
    ``posted``) apply to ``catch_up`` only; ``reference_event_id`` to
    ``acknowledge`` only.

    Pass ``expected_drift_detected_at`` as the ``drift_detected_at`` of the
    preview the decision was made on: the resolution is refused if the item
    was flagged again since, and must be previewed again.
    """
    if isinstance(posting_date, str):
      posting_date = datetime.date.fromisoformat(posting_date)
    if isinstance(expected_drift_detected_at, str):
      expected_drift_detected_at = datetime.datetime.fromisoformat(
        expected_drift_detected_at
      )
    body = ResolveReconcilingItemRequest(
      event_id=event_id,
      expected_drift_detected_at=(
        expected_drift_detected_at if expected_drift_detected_at is not None else UNSET
      ),
      disposition=(
        ResolveReconcilingItemRequestDispositionType0(disposition)
        if disposition is not None
        else UNSET
      ),
      posting_date=posting_date if posting_date is not None else UNSET,
      status=(
        ResolveReconcilingItemRequestStatus(status) if status is not None else UNSET
      ),
      note=note if note is not None else UNSET,
      reference_event_id=(
        reference_event_id if reference_event_id is not None else UNSET
      ),
    )
    response = op_resolve_reconciling_item(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Resolve reconciling item", response)
    return self._typed_result(
      "Resolve reconciling item", envelope, ResolveReconcilingItemResponse
    )

  # ── Reconciliations ─────────────────────────────────────────────────

  def list_reconciliations(
    self, graph_id: str, period: str, entity_id: str | None = None
  ) -> ReconciliationList | None:
    """Every reconciliation block's standing at a period end (``YYYY-MM``).

    A block not yet compared for the period reads ``not_started``.
    Comparisons are recorded by `refresh_reconciliations` and
    `record_statement_balance`.
    """
    data = self._query(
      graph_id,
      LIST_LEDGER_RECONCILIATIONS_GQL,
      {"period": period, "entityId": entity_id},
    )
    return ListLedgerReconciliations.model_validate(data).reconciliations

  def preview_reconciliations(
    self,
    graph_id: str,
    period: str,
    *,
    method: PreviewReconciliationsRequestMethod | str | None = None,
    include_tied: bool | None = None,
    entity_id: str | None = None,
  ) -> ReconciliationPreviewResponse:
    """Compare the ledger with something outside it. Records nothing.

    ``method`` picks the check: ``source_ledger`` (the default, which needs a
    connected QuickBooks ledger), ``schedule_register`` or ``statement``.
    ``include_tied`` also returns the accounts that tie. ``entity_id`` checks
    a subsidiary's books; omitted, the group parent's.
    """
    body = PreviewReconciliationsRequest(
      period=period,
      method=(
        PreviewReconciliationsRequestMethod(method) if method is not None else UNSET
      ),
      include_tied=include_tied if include_tied is not None else UNSET,
      entity_id=entity_id if entity_id is not None else UNSET,
    )
    response = op_preview_reconciliations(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Preview reconciliations", response)
    return self._typed_result(
      "Preview reconciliations", envelope, ReconciliationPreviewResponse
    )

  def refresh_reconciliations(
    self, graph_id: str, period: str, *, entity_id: str | None = None
  ) -> ReconciliationListResponse:
    """Run every reconciliation that applies at a period end and record each
    result on its block. ``notes`` names any check that could not run.
    ``entity_id`` runs a subsidiary's; omitted, the group parent's."""
    body = RefreshReconciliationsRequest(
      period=period, entity_id=entity_id if entity_id is not None else UNSET
    )
    response = op_refresh_reconciliations(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Refresh reconciliations", response)
    return self._typed_result(
      "Refresh reconciliations", envelope, ReconciliationListResponse
    )

  def record_statement_balance(
    self,
    graph_id: str,
    *,
    element_id: str,
    as_of: str | datetime.date,
    balance: float,
    document_id: str | None = None,
    note: str | None = None,
    entity_id: str | None = None,
  ) -> ReconciliationSummary:
    """Record a statement's ending balance for a balance-sheet account and
    reconcile the account to it for the period the statement ends in.

    ``balance`` is as the statement shows it: a positive number in the
    account's normal direction (money in a bank account, or the amount owed
    on a loan or a card). ``as_of`` is the statement's ending date.
    ``document_id`` names the statement itself, as a document already on
    the graph. ``entity_id`` names the subsidiary whose account it is;
    omitted, the group parent. Writes no books.
    """
    body = RecordStatementBalanceRequest(
      element_id=element_id,
      entity_id=entity_id if entity_id is not None else UNSET,
      as_of=datetime.date.fromisoformat(as_of) if isinstance(as_of, str) else as_of,
      balance=balance,
      document_id=document_id if document_id is not None else UNSET,
      note=note if note is not None else UNSET,
    )
    response = op_record_statement_balance(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Record statement balance", response)
    return self._typed_result(
      "Record statement balance", envelope, ReconciliationSummary
    )

  def set_reconciliation_policy(
    self,
    graph_id: str,
    structure_id: str,
    *,
    required_for_close: bool | None = None,
    materiality: float | None = None,
    review_required: bool | None = None,
    separate_reviewer: bool | None = None,
    statement_cycle: SetReconciliationPolicyRequestStatementCycleType0
    | str
    | None = None,
  ) -> ReconciliationPolicyResponse:
    """Change how much the close cares about one reconciliation. An omitted
    field keeps its value. ``statement_cycle`` (``monthly``, ``quarterly`` or
    ``annual``) applies to statement reconciliations only."""
    body = SetReconciliationPolicyRequest(
      structure_id=structure_id,
      required_for_close=(
        required_for_close if required_for_close is not None else UNSET
      ),
      materiality=materiality if materiality is not None else UNSET,
      review_required=review_required if review_required is not None else UNSET,
      separate_reviewer=(separate_reviewer if separate_reviewer is not None else UNSET),
      statement_cycle=(
        SetReconciliationPolicyRequestStatementCycleType0(statement_cycle)
        if statement_cycle is not None
        else UNSET
      ),
    )
    response = op_set_reconciliation_policy(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Set reconciliation policy", response)
    return self._typed_result(
      "Set reconciliation policy", envelope, ReconciliationPolicyResponse
    )

  def sign_off_reconciliation(
    self,
    graph_id: str,
    structure_id: str,
    period: str,
    note: str | None = None,
  ) -> ReconciliationSummary:
    """Sign off a reconciled period as its reviewer. Only a member of the
    graph can; a later change to any balance lapses the sign-off."""
    body = SignOffReconciliationRequest(
      structure_id=structure_id,
      period=period,
      note=note if note is not None else UNSET,
    )
    response = op_sign_off_reconciliation(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Sign off reconciliation", response)
    return self._typed_result(
      "Sign off reconciliation", envelope, ReconciliationSummary
    )

  # ── Reports ─────────────────────────────────────────────────────────

  def create_report(
    self,
    graph_id: str,
    name: str,
    mapping_id: str,
    period_start: str | datetime.date,
    period_end: str | datetime.date,
    taxonomy_id: str = "rs-gaap",
    period_type: str = "quarterly",
    comparative: bool = True,
    periods: list[PeriodSpec | dict[str, Any]] | None = None,
    entity_id: str | None = None,
  ) -> ReportResponse:
    """Generate report facts from the ledger and publish a Report
    definition. Synchronous — returns the published report header.

    ``taxonomy_id`` defaults to ``"rs-gaap"``, the canonical reporting
    vocabulary (matches the backend's ``CreateReportRequest`` default).

    ``periods`` sets the columns explicitly — ``PeriodSpec`` or
    ``{"start", "end", "label"}`` dicts — for multi-period layouts
    (YTD-by-quarter, multi-year). When given, the server ignores
    ``period_start`` / ``period_end`` / ``comparative``.

    ``entity_id`` is the entity the report is for; ``None`` = the entity
    whose chart ``mapping_id`` maps from. Named alongside another entity's
    mapping, the server refuses it.
    """
    body = CreateReportRequest(
      name=name,
      mapping_id=mapping_id,
      period_start=_as_date(period_start),
      period_end=_as_date(period_end),
      taxonomy_id=taxonomy_id,
      period_type=period_type,
      comparative=comparative,
    )
    if periods:
      body.periods = [
        p if isinstance(p, PeriodSpec) else PeriodSpec.from_dict(p) for p in periods
      ]
    if entity_id:
      body.entity_id = entity_id
    response = op_create_report(graph_id=graph_id, body=body, client=self._get_client())
    envelope = self._call_op("Create report", response)
    return self._typed_result("Create report", envelope, ReportResponse)

  def list_reports(
    self,
    graph_id: str,
    lifecycle: str | None = None,
    entity_id: str | None = None,
    structures: bool = False,
  ) -> list[ListLedgerReportsReportsReports]:
    """List reports for a graph (includes received shared reports).

    Args:
        graph_id: The graph to list.
        lifecycle: ``"current"`` (the server default) leaves archived
            reports out, ``"archived"`` returns only those, ``"all"`` every
            report. The enum names ``"CURRENT"`` / ``"ARCHIVED"`` /
            ``"ALL"`` are also accepted.
        entity_id: one entity's reports; the group parent's when omitted.
        structures: also return each report's sections. Left out by default
            (each report's ``structures`` is then an empty list): a received
            report brings about a hundred, so a list that only names its
            reports should not carry them. One report's sections come from
            ``get_report``.
    """
    variables = strip_none_vars(
      {
        "lifecycle": lifecycle.upper() if lifecycle else None,
        "entityId": entity_id,
        "structures": True if structures else None,
      }
    )
    data = self._query(graph_id, LIST_LEDGER_REPORTS_GQL, variables or None)
    page = ListLedgerReports.model_validate(data).reports
    reports = page.reports if page else []
    for report in reports:
      if report.structures is None:
        report.structures = []
    return reports

  def get_report(self, graph_id: str, report_id: str) -> LedgerReport | None:
    """Get a single report with its period list + available structures."""
    data = self._query(graph_id, GET_LEDGER_REPORT_GQL, {"reportId": report_id})
    return GetLedgerReport.model_validate(data).report

  def get_report_package(self, graph_id: str, report_id: str) -> ReportPackage | None:
    """Rehydrate a Report as a package — Report metadata + N rendered
    `InformationBlock` envelopes (one per attached FactSet).

    Single round trip: returns everything needed to render BS + IS (and any
    other statements the Report generated) without per-section fetches.
    Each item's ``block`` is a fully-rehydrated ``InformationBlock`` envelope
    pinned to its specific FactSet snapshot.
    """
    data = self._query(graph_id, GET_LEDGER_REPORT_PACKAGE_GQL, {"reportId": report_id})
    return GetLedgerReportPackage.model_validate(data).report_package

  def get_statement(
    self, graph_id: str, report_id: str, block_type: str
  ) -> LedgerStatement | None:
    """Render a financial statement — facts viewed through a structure.

    `block_type`: income_statement, balance_sheet, cash_flow_statement, ...
    """
    data = self._query(
      graph_id,
      GET_LEDGER_STATEMENT_GQL,
      {"reportId": report_id, "blockType": block_type},
    )
    return GetLedgerStatement.model_validate(data).statement

  def regenerate_report(
    self,
    graph_id: str,
    report_id: str,
    period_start: str | None = None,
    period_end: str | None = None,
  ) -> ReportResponse:
    """Re-run fact generation for an existing Report against the latest
    ledger state. Synchronous — returns the regenerated report header.
    """
    body = RegenerateReportOperation(
      report_id=report_id,
      period_start=_as_date(period_start) if period_start is not None else UNSET,
      period_end=_as_date(period_end) if period_end is not None else UNSET,
    )
    response = op_regenerate_report(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Regenerate report", response)
    return self._typed_result("Regenerate report", envelope, ReportResponse)

  def delete_report(self, graph_id: str, report_id: str) -> DeleteResult:
    """Delete a report and its generated facts."""
    body = DeleteReportOperation(report_id=report_id)
    response = op_delete_report(graph_id=graph_id, body=body, client=self._get_client())
    envelope = self._call_op("Delete report", response)
    return self._typed_result(
      "Delete report", envelope, DeleteResult, sentinel_on_empty=True
    )

  def share_report(
    self, graph_id: str, report_id: str, publish_list_id: str
  ) -> ShareReportResponse:
    """Share a published report to every member of a publish list. Each
    target receives an independent copy; per-recipient outcomes appear
    in the response's ``results`` list.
    """
    body = ShareReportOperation(report_id=report_id, publish_list_id=publish_list_id)
    response = op_share_report(graph_id=graph_id, body=body, client=self._get_client())
    envelope = self._call_op("Share report", response)
    return self._typed_result("Share report", envelope, ShareReportResponse)

  def download_report_bundle(
    self,
    graph_id: str,
    report_id: str,
    *,
    format: str = "holon-jsonld",
    to: str | Path | None = None,
    expires_in: int = 300,
  ) -> ReportBundleDownload:
    """Download a published Report's serialization bundle.

    A download is a read, so the presigned URL is resolved through the
    GraphQL ``reportDownloadUrl`` field (the REST download route was
    retired). Every flavor resolves to a short-lived presigned S3 URL —
    the holon is stamped at publish time; the Tavi model, the XBRL, the
    DataBook, the workbook and the holon with lineage are materialized +
    cached on first request. The client follows the URL and pulls the bytes.

    Args:
        graph_id: Graph identifier owning the Report.
        report_id: Report identifier (``rpt_``-prefixed ULID).
        format: Serialization flavor — ``"holon-jsonld"`` (default, the
            dataset-form scene/boundary/projection holon, the primary
            serialization, stamped at publish), ``"tavi"`` (the
            Project Tavi compiled model), ``"xbrl-2.1"``, or
            ``"holon-jsonld-lineage"`` (the holon with its ``#lineage`` graph:
            the ledger lines, entries and events behind every frozen figure,
            for this graph's own members), or ``"databook"`` (the holon as
            a Markdown document a person reads: each value links to its fact
            in the holon, which it names as its source; to the holon what
            inline XBRL is to XBRL), or ``"workbook"`` (the holon as an
            Excel file: a sheet per section, each line's breakdowns beneath
            it, every number the reported fact and no formulas). The enum
            names ``"TAVI"`` / ``"HOLON_JSONLD"`` / ``"HOLON_JSONLD_LINEAGE"``
            / ``"DATABOOK"`` / ``"WORKBOOK"`` / ``"XBRL_2_1"`` are also
            accepted.
        to: Optional file path to write the bytes to. When set, the
            returned ``ReportBundleDownload.path`` points at the
            written file.
        expires_in: Presigned URL lifetime in seconds (60–3600).

    Returns:
        :class:`ReportBundleDownload` with the artifact bytes,
        server-suggested filename, content type, generation count,
        and (when ``to`` is set) the path written.

    Raises:
        RuntimeError: the report doesn't exist, or the presigned URL
            could not be followed.
        GraphQLError: the report exists but has no published bundle
            (``REPORT_BUNDLE_NOT_AVAILABLE``), or another GraphQL error.
        httpx.TimeoutException: following the presigned URL exceeded
            ``self.timeout`` (passed through unwrapped so callers with
            their own retry / backoff can distinguish it from a generic
            failure).
        httpx.RequestError: any other transport-level failure (DNS,
            connection refused, TLS); not wrapped so the original
            networking context surfaces in tracebacks.
    """
    gql_format = _DOWNLOAD_FORMAT_ALIASES.get(format.lower(), format)
    data = self._query(
      graph_id,
      GET_LEDGER_REPORT_DOWNLOAD_URL_GQL,
      {"reportId": report_id, "format": gql_format, "expiresIn": expires_in},
    )
    info = GetLedgerReportDownloadUrl.model_validate(data).report_download_url
    if info is None:
      raise RuntimeError(f"Report '{report_id}' not found.")

    download_url = info.download_url
    with httpx.Client(timeout=self.timeout) as client:
      # Presigned URL is pre-authorized — no auth headers attached.
      artifact = client.get(download_url)
    if artifact.status_code != 200:
      raise RuntimeError(
        f"Failed to follow presigned URL ({artifact.status_code}): {artifact.text}"
      )

    generation_count = info.generation_count
    default_ext = {
      "XBRL_2_1": "zip",
      "HOLON_JSONLD": "holon.jsonld",
      "HOLON_JSONLD_LINEAGE": "lineage.holon.jsonld",
      "DATABOOK": "databook.md",
      "WORKBOOK": "xlsx",
    }.get(gql_format, "tavi.json")
    filename = (
      _parse_filename(artifact.headers.get("content-disposition", ""))
      or f"{report_id}-g{generation_count or 1}.{default_ext}"
    )
    result = ReportBundleDownload(
      content=artifact.content,
      filename=filename,
      format=info.format,
      content_type=info.content_type,
      generation_count=generation_count,
    )
    if to is not None:
      path = Path(to)
      path.parent.mkdir(parents=True, exist_ok=True)
      path.write_bytes(result.content)
      result.path = path
    return result

  def file_report(self, graph_id: str, report_id: str) -> ReportResponse:
    """Transition a Report's filing_status to 'filed' — locks the package.

    Allowed from 'draft' or 'under_review', and only once the books are
    closed through every period the Report states. Stamps filed_at +
    filed_by from the auth context + server clock.
    """
    body = FileReportRequest(report_id=report_id)
    response = op_file_report(graph_id=graph_id, body=body, client=self._get_client())
    envelope = self._call_op("File report", response)
    return self._typed_result("File report", envelope, ReportResponse)

  def transition_filing_status(
    self, graph_id: str, report_id: str, target_status: str
  ) -> ReportResponse:
    """Move a Report along the non-file legs of the filing lifecycle.

    Use ``file_report()`` to file a draft so audit fields land cleanly.
    Other transitions (draft ↔ under_review, filed ↔ archived) go through
    here so the legal-transition graph stays in one place. Archiving takes
    a filed report off the current list without deleting it; unarchiving
    (``target_status="filed"``) brings it back.
    """
    body = TransitionFilingStatusRequest(
      report_id=report_id, target_status=target_status
    )
    response = op_transition_filing_status(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Transition filing status", response)
    return self._typed_result("Transition filing status", envelope, ReportResponse)

  def is_shared_report(self, report: dict[str, Any] | Any) -> bool:
    """Check if a report was received via sharing (vs locally created)."""
    if isinstance(report, dict):
      return report.get("source_graph_id") is not None
    return getattr(report, "source_graph_id", None) is not None

  def revoke_report_share(
    self, graph_id: str, report_id: str, target_graph_id: str
  ) -> RevokeReportShareResponse:
    """Withdraw a report previously shared to one recipient graph.

    The sender's half of the share controls: deletes the copy from that
    recipient's schema and marks the share revoked. Scoped to a single
    recipient, so withdrawing a distribution to a whole publish list is
    one call per member.

    A recipient who already deleted the copy themselves is not an error —
    the share is still marked revoked and ``copy_deleted`` comes back
    False. The linked entity in the recipient's graph is left in place, so
    an investor's declared holding survives the withdrawal.
    """
    body = RevokeReportShareOperation(
      report_id=report_id, target_graph_id=target_graph_id
    )
    response = op_revoke_report_share(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Revoke report share", response)
    return self._typed_result(
      "Revoke report share", envelope, RevokeReportShareResponse
    )

  def list_report_shares(
    self,
    graph_id: str,
    report_id: str | None = None,
    include_revoked: bool = False,
    limit: int = 100,
    offset: int = 0,
  ) -> ReportSharesPage | None:
    """Where this graph's reports have been shared — the sender's record
    behind `share_report` and `revoke_report_share`.

    `report_id` narrows to one report; omitted, the list is the graph's whole
    distribution log. Revoked shares stay out unless `include_revoked` is set:
    a recipient shared to, revoked, and shared to again has one revoked row
    and one live.
    """
    data = self._query(
      graph_id,
      LIST_LEDGER_REPORT_SHARES_GQL,
      {
        "reportId": report_id,
        "includeRevoked": include_revoked,
        "limit": limit,
        "offset": offset,
      },
    )
    return ListLedgerReportShares.model_validate(data).report_shares

  # ── Blocked source graphs ────────────────────────────────────────────
  #
  # Sharing is authorized capability-style: whoever holds this graph's id
  # can copy a published report into it. These are the recipient's exit.

  def list_blocked_source_graphs(
    self, graph_id: str, limit: int = 100, offset: int = 0
  ) -> BlockedSourceGraphsPage | None:
    """List source graphs barred from sharing reports into this graph."""
    data = self._query(
      graph_id,
      LIST_LEDGER_BLOCKED_SOURCE_GRAPHS_GQL,
      {"limit": limit, "offset": offset},
    )
    return ListLedgerBlockedSourceGraphs.model_validate(data).blocked_source_graphs

  def block_source_graph(
    self,
    graph_id: str,
    source_graph_id: str,
    reason: str | None = None,
    purge: bool = False,
  ) -> BlockSourceGraphResult:
    """Bar ``source_graph_id`` from sharing reports into ``graph_id``.

    Read the sender's id off the ``source_graph_id`` provenance field of a
    report that was shared to you. Blocking is idempotent: re-blocking
    returns ``already_blocked=True`` and preserves the original
    ``blocked_at``.

    With ``purge``, every report already shared in from that source is
    deleted along with its fact sets and facts; reports this graph
    authored are never touched. ``reason`` is a note for your own records
    and is never disclosed to the sender.
    """
    body = BlockSourceGraphOperation(
      source_graph_id=source_graph_id,
      reason=reason if reason is not None else UNSET,
      purge=purge,
    )
    response = op_block_source_graph(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Block source graph", response)
    return self._typed_result("Block source graph", envelope, BlockSourceGraphResult)

  def unblock_source_graph(
    self, graph_id: str, source_graph_id: str
  ) -> BlockedSourceGraphResponse:
    """Lift a block, allowing that source to share in again.

    Reports removed by an earlier purge are not restored — unblocking
    reopens the channel, it does not undo.
    """
    body = UnblockSourceGraphOperation(source_graph_id=source_graph_id)
    response = op_unblock_source_graph(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Unblock source graph", response)
    return self._typed_result(
      "Unblock source graph", envelope, BlockedSourceGraphResponse
    )

  # ── Publish Lists ────────────────────────────────────────────────────

  def list_publish_lists(
    self, graph_id: str, limit: int = 100, offset: int = 0
  ) -> PublishListsPage | None:
    """List publish lists with pagination."""
    data = self._query(
      graph_id, LIST_LEDGER_PUBLISH_LISTS_GQL, {"limit": limit, "offset": offset}
    )
    return ListLedgerPublishLists.model_validate(data).publish_lists

  def get_publish_list(self, graph_id: str, list_id: str) -> PublishList | None:
    """Get a single publish list with its full member list."""
    data = self._query(graph_id, GET_LEDGER_PUBLISH_LIST_GQL, {"listId": list_id})
    return GetLedgerPublishList.model_validate(data).publish_list

  def create_publish_list(
    self, graph_id: str, name: str, description: str | None = None
  ) -> PublishListResponse:
    """Create a new publish list."""
    body = CreatePublishListRequest(
      name=name,
      description=description if description is not None else UNSET,
    )
    response = op_create_publish_list(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Create publish list", response)
    return self._typed_result("Create publish list", envelope, PublishListResponse)

  def update_publish_list(
    self,
    graph_id: str,
    list_id: str,
    name: str | None = None,
    description: str | None = None,
  ) -> PublishListResponse:
    """Update a publish list's name or description."""
    body = UpdatePublishListOperation(
      list_id=list_id,
      name=name if name is not None else UNSET,
      description=description if description is not None else UNSET,
    )
    response = op_update_publish_list(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Update publish list", response)
    return self._typed_result("Update publish list", envelope, PublishListResponse)

  def delete_publish_list(self, graph_id: str, list_id: str) -> DeleteResult:
    """Delete a publish list."""
    body = DeletePublishListOperation(list_id=list_id)
    response = op_delete_publish_list(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Delete publish list", response)
    return self._typed_result(
      "Delete publish list", envelope, DeleteResult, sentinel_on_empty=True
    )

  def add_publish_list_members(
    self, graph_id: str, list_id: str, target_graph_ids: list[str]
  ) -> list[PublishListMemberResponse]:
    """Add target graphs as members of a publish list. Returns the
    membership rows that were just created."""
    body = AddPublishListMembersOperation(
      list_id=list_id, target_graph_ids=target_graph_ids
    )
    response = op_add_publish_list_members(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Add publish list members", response)
    result = envelope.result
    if not isinstance(result, list):
      raise RuntimeError(
        f"Add publish list members: expected list result, got "
        f"{type(result).__name__}: {envelope!r}"
      )
    return result

  def remove_publish_list_member(
    self, graph_id: str, list_id: str, member_id: str
  ) -> DeleteResult:
    """Remove a single member from a publish list."""
    body = RemovePublishListMemberOperation(list_id=list_id, member_id=member_id)
    response = op_remove_publish_list_member(
      graph_id=graph_id, body=body, client=self._get_client()
    )
    envelope = self._call_op("Remove publish list member", response)
    return self._typed_result(
      "Remove publish list member", envelope, DeleteResult, sentinel_on_empty=True
    )
