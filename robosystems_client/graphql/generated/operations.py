__all__ = [
  "AGED_PAYABLES_GQL",
  "AGED_RECEIVABLES_GQL",
  "CLASSIFICATION_STATS_GQL",
  "DISCHARGE_CANDIDATES_GQL",
  "FLOW_CANDIDATES_GQL",
  "GET_INFORMATION_BLOCK_GQL",
  "GET_INVESTOR_ADJUSTED_REPORT_GQL",
  "GET_INVESTOR_CHECK_DISPOSITIONS_GQL",
  "GET_INVESTOR_HOLDINGS_GQL",
  "GET_INVESTOR_PORTFOLIO_BLOCK_GQL",
  "GET_INVESTOR_POSITION_GQL",
  "GET_INVESTOR_REPORT_MAPPING_GQL",
  "GET_INVESTOR_SECURITY_GQL",
  "GET_INVESTOR_STANDARDIZATION_GQL",
  "GET_LEDGER_ACCOUNT_REGISTER_GQL",
  "GET_LEDGER_ACCOUNT_ROLLUPS_GQL",
  "GET_LEDGER_ACCOUNT_TREE_GQL",
  "GET_LEDGER_AGENT_GQL",
  "GET_LEDGER_ALLOCATION_SHARE_GQL",
  "GET_LEDGER_CLOSING_BOOK_STRUCTURES_GQL",
  "GET_LEDGER_ENTITY_GQL",
  "GET_LEDGER_EVENT_BLOCK_GQL",
  "GET_LEDGER_EVENT_HANDLER_GQL",
  "GET_LEDGER_FISCAL_CALENDAR_GQL",
  "GET_LEDGER_MAPPED_TRIAL_BALANCE_GQL",
  "GET_LEDGER_MAPPING_COVERAGE_GQL",
  "GET_LEDGER_MAPPING_GQL",
  "GET_LEDGER_PERIOD_CLOSE_STATUS_GQL",
  "GET_LEDGER_PERIOD_DRAFTS_GQL",
  "GET_LEDGER_PUBLISH_LIST_GQL",
  "GET_LEDGER_REPORTING_TAXONOMY_GQL",
  "GET_LEDGER_REPORT_DOWNLOAD_URL_GQL",
  "GET_LEDGER_REPORT_GQL",
  "GET_LEDGER_REPORT_PACKAGE_GQL",
  "GET_LEDGER_STATEMENT_GQL",
  "GET_LEDGER_SUMMARY_GQL",
  "GET_LEDGER_TRANSACTION_GQL",
  "GET_LEDGER_TRIAL_BALANCE_GQL",
  "GET_LIBRARY_ELEMENT_ARCS_GQL",
  "GET_LIBRARY_ELEMENT_CLASSIFICATIONS_GQL",
  "GET_LIBRARY_ELEMENT_EQUIVALENTS_GQL",
  "GET_LIBRARY_ELEMENT_GQL",
  "GET_LIBRARY_TAXONOMY_GQL",
  "LIST_CHART_TEMPLATES_GQL",
  "LIST_INDUSTRIES_GQL",
  "LIST_INFORMATION_BLOCKS_GQL",
  "LIST_INFORMATION_BLOCK_SUMMARIES_GQL",
  "LIST_INVESTOR_FRAMEWORKS_GQL",
  "LIST_INVESTOR_PORTFOLIOS_GQL",
  "LIST_INVESTOR_POSITIONS_GQL",
  "LIST_INVESTOR_REPORT_MAPPINGS_GQL",
  "LIST_INVESTOR_SECURITIES_GQL",
  "LIST_LEDGER_ACCOUNTS_GQL",
  "LIST_LEDGER_AGENTS_GQL",
  "LIST_LEDGER_ALLOCATION_OVERRIDES_GQL",
  "LIST_LEDGER_BANK_ACCOUNTS_GQL",
  "LIST_LEDGER_BLOCKED_SOURCE_GRAPHS_GQL",
  "LIST_LEDGER_DIMENSIONS_GQL",
  "LIST_LEDGER_ELEMENTS_GQL",
  "LIST_LEDGER_ENTITIES_GQL",
  "LIST_LEDGER_EVENT_BLOCKS_GQL",
  "LIST_LEDGER_EVENT_HANDLERS_GQL",
  "LIST_LEDGER_JOURNAL_ENTRIES_GQL",
  "LIST_LEDGER_MAPPINGS_GQL",
  "LIST_LEDGER_PUBLISH_LISTS_GQL",
  "LIST_LEDGER_RECONCILIATIONS_GQL",
  "LIST_LEDGER_REPORTS_GQL",
  "LIST_LEDGER_REPORT_SHARES_GQL",
  "LIST_LEDGER_STRUCTURES_GQL",
  "LIST_LEDGER_TAXONOMIES_GQL",
  "LIST_LEDGER_TRANSACTIONS_GQL",
  "LIST_LEDGER_UNMAPPED_ELEMENTS_GQL",
  "LIST_LIBRARY_ELEMENTS_GQL",
  "LIST_LIBRARY_STRUCTURES_GQL",
  "LIST_LIBRARY_TAXONOMIES_GQL",
  "LIST_LIBRARY_TAXONOMY_ARCS_GQL",
  "MAPPING_CANDIDATES_GQL",
  "OPEN_ITEMS_FOR_AGENT_GQL",
  "SEARCH_LIBRARY_ELEMENTS_GQL",
]

GET_INVESTOR_ADJUSTED_REPORT_GQL = """
query GetInvestorAdjustedReport($reportId: String!, $periodEnd: Date) {
  adjustedReport(reportId: $reportId, periodEnd: $periodEnd) {
    reportId
    entityId
    periodEnd
    scenarioId
    adjustmentId
    adjustments {
      id
      element
      amount
      reason
      category
      periodStart
      createdBy
      createdAt
      suggestedBy
      supersedes
      supersededBy
      withdrawnAt
      withdrawnBy
      acceptedBy
      acceptedAt
    }
    lines {
      element
      name
      kind
      reported
      adjustment
      adjusted
      factId
      reportedFactId
      adjustmentIds
      weights
    }
    notApplied
    metrics {
      element
      name
      reported
      adjusted
      factId
      reportedFactId
      formula
      sourceFactIds
    }
  }
}
"""

GET_INVESTOR_CHECK_DISPOSITIONS_GQL = """
query GetInvestorCheckDispositions($reportId: String!) {
  checkDispositions(reportId: $reportId) {
    reportId
    entityId
    dispositionId
    failing
    disposed
    accepted
    checks {
      total
      calcGroup
      section
      message
      tolerance
      differences
      holds
      disposition {
        id
        total
        calcGroup
        section
        differences
        category
        reason
        createdBy
        createdAt
        suggestedBy
        supersedes
        supersededBy
        withdrawnAt
        withdrawnBy
        acceptedBy
        acceptedAt
      }
    }
    dispositions {
      id
      total
      calcGroup
      section
      differences
      category
      reason
      createdBy
      createdAt
      suggestedBy
      supersedes
      supersededBy
      withdrawnAt
      withdrawnBy
      acceptedBy
      acceptedAt
    }
  }
}
"""

GET_INVESTOR_HOLDINGS_GQL = """
query GetInvestorHoldings($portfolioId: String!) {
  holdings(portfolioId: $portfolioId) {
    totalEntities
    totalPositions
    holdings {
      entityId
      entityName
      sourceGraphId
      totalCostBasisDollars
      totalCurrentValueDollars
      positionCount
      markedPositionCount
      currentValueIsPartial
      securities {
        securityId
        securityName
        securityType
        quantity
        quantityType
        costBasisDollars
        currentValueDollars
      }
    }
  }
}
"""

GET_INVESTOR_PORTFOLIO_BLOCK_GQL = """
query GetInvestorPortfolioBlock($portfolioId: String!) {
  portfolioBlock(portfolioId: $portfolioId) {
    id
    name
    description
    strategy
    inceptionDate
    baseCurrency
    owner {
      id
      name
      sourceGraphId
    }
    positions {
      id
      quantity
      quantityType
      costBasisDollars
      currentValueDollars
      valuationDate
      valuationSource
      acquisitionDate
      status
      notes
      security {
        id
        name
        securityType
        securitySubtype
        isActive
        sourceGraphId
        issuer {
          id
          name
          sourceGraphId
        }
      }
    }
    totalCostBasisDollars
    totalCurrentValueDollars
    activePositionCount
    markedPositionCount
    currentValueIsPartial
    createdAt
    updatedAt
  }
}
"""

GET_INVESTOR_POSITION_GQL = """
query GetInvestorPosition($positionId: String!) {
  position(positionId: $positionId) {
    id
    portfolioId
    securityId
    securityName
    entityName
    quantity
    quantityType
    costBasis
    costBasisDollars
    currency
    currentValue
    currentValueDollars
    valuationDate
    valuationSource
    acquisitionDate
    dispositionDate
    status
    notes
    createdAt
    updatedAt
  }
}
"""

GET_INVESTOR_REPORT_MAPPING_GQL = """
query GetInvestorReportMapping($mappingId: String!, $reportId: String, $faceSections: [String!]) {
  reportMapping(
    mappingId: $mappingId
    reportId: $reportId
    faceSections: $faceSections
  ) {
    mappingId
    entityId
    targetTaxonomyId
    version
    status
    suggestedBy
    reviewedBy
    reviewedAt
    reviewNote
    periods
    rules {
      target
      name
      kind
      values
      terms {
        element
        name
        weight
        values
      }
      absent
      note
      remainder {
        reported
        of
      }
      computedFrom {
        element
        weight
      }
    }
    ties {
      target
      reported {
        element
        weight
      }
    }
    byPeriod {
      periodEnd
      checks {
        check
        ok
        detail
        exact
        difference
      }
      left {
        element
        name
        value
        isTotal
      }
    }
    problems
  }
}
"""

GET_INVESTOR_SECURITY_GQL = """
query GetInvestorSecurity($securityId: String!) {
  security(securityId: $securityId) {
    id
    entityId
    entityName
    sourceGraphId
    name
    securityType
    securitySubtype
    terms
    isActive
    authorizedShares
    outstandingShares
    createdAt
    updatedAt
  }
}
"""

GET_INVESTOR_STANDARDIZATION_GQL = """
query GetInvestorStandardization($reportId: String!) {
  standardization(reportId: $reportId) {
    reportId
    entityId
    periodEnd
    sourceReportId
    sourceMissing
    mappingId
    mappingVersion
    mappingStatus
    targetTaxonomyId
    targetVersion
    checks {
      check
      ok
      detail
      exact
      difference
    }
    coverage
    left {
      element
      name
      value
      isTotal
    }
    problems
    warnings
    earlierPeriods {
      periodStart
      periodEnd
      checks {
        check
        ok
        detail
        exact
        difference
      }
      problems
      warnings
    }
  }
}
"""

LIST_INVESTOR_FRAMEWORKS_GQL = """
query ListInvestorFrameworks {
  frameworks {
    frameworks {
      id
      name
      version
      statements {
        id
        name
        blockType
        elementCount
      }
      metricBlocks {
        id
        name
        blockType
        elementCount
      }
      lineCount
      totalCount
      mappingCount
    }
  }
}
"""

LIST_INVESTOR_PORTFOLIOS_GQL = """
query ListInvestorPortfolios($limit: Int! = 100, $offset: Int! = 0) {
  portfolios(limit: $limit, offset: $offset) {
    portfolios {
      id
      name
      description
      strategy
      inceptionDate
      baseCurrency
      createdAt
      updatedAt
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_INVESTOR_POSITIONS_GQL = """
query ListInvestorPositions($portfolioId: String, $securityId: String, $status: String, $limit: Int! = 100, $offset: Int! = 0) {
  positions(
    portfolioId: $portfolioId
    securityId: $securityId
    status: $status
    limit: $limit
    offset: $offset
  ) {
    positions {
      id
      portfolioId
      securityId
      securityName
      entityName
      quantity
      quantityType
      costBasis
      costBasisDollars
      currency
      currentValue
      currentValueDollars
      valuationDate
      valuationSource
      acquisitionDate
      dispositionDate
      status
      notes
      createdAt
      updatedAt
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_INVESTOR_REPORT_MAPPINGS_GQL = """
query ListInvestorReportMappings($entityId: String, $taxonomyId: String) {
  reportMappings(entityId: $entityId, taxonomyId: $taxonomyId) {
    mappings {
      mappingId
      entityId
      entityName
      targetTaxonomyId
      version
      status
      reviewedBy
      reviewedAt
      ruleCount
      standardizedReports {
        reportId
        sourceReportId
        periodEnd
        mappingVersion
      }
    }
  }
}
"""

LIST_INVESTOR_SECURITIES_GQL = """
query ListInvestorSecurities($entityId: String, $securityType: String, $isActive: Boolean, $limit: Int! = 100, $offset: Int! = 0) {
  securities(
    entityId: $entityId
    securityType: $securityType
    isActive: $isActive
    limit: $limit
    offset: $offset
  ) {
    securities {
      id
      entityId
      entityName
      sourceGraphId
      name
      securityType
      securitySubtype
      terms
      isActive
      authorizedShares
      outstandingShares
      createdAt
      updatedAt
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

AGED_PAYABLES_GQL = """
query AgedPayables($asOf: Date, $entityId: String, $scope: String! = "entity") {
  agedPayables(asOf: $asOf, entityId: $entityId, scope: $scope) {
    kind
    asOf
    scope
    entityId
    memberEntityIds
    buckets {
      currentCents
      oneToThirtyCents
      thirtyOneToSixtyCents
      sixtyOneToNinetyCents
      overNinetyCents
      unappliedCreditCents
      totalCents
    }
    agents {
      agentId
      agentName
      openItemCount
      oldestDueDate
      buckets {
        currentCents
        oneToThirtyCents
        thirtyOneToSixtyCents
        sixtyOneToNinetyCents
        overNinetyCents
        unappliedCreditCents
        totalCents
      }
    }
    defaultedDueDateCount
    intercompany {
      eventId
      entityId
      agentId
      occurredOn
      documentNumber
      description
      originalCents
      settledCents
      openCents
      currency
      dueDate
      dueDateBasis
      daysPastDue
      bucket
    }
    pairs {
      creditorEntityId
      debtorEntityId
      receivableCents
      payableCents
      differenceCents
    }
    tieOuts {
      entityId
      accounts {
        elementId
        code
        name
      }
      controlBalanceCents
      openItemsCents
      pendingCloseCents
      differenceCents
    }
  }
}
"""

AGED_RECEIVABLES_GQL = """
query AgedReceivables($asOf: Date, $entityId: String, $scope: String! = "entity") {
  agedReceivables(asOf: $asOf, entityId: $entityId, scope: $scope) {
    kind
    asOf
    scope
    entityId
    memberEntityIds
    buckets {
      currentCents
      oneToThirtyCents
      thirtyOneToSixtyCents
      sixtyOneToNinetyCents
      overNinetyCents
      unappliedCreditCents
      totalCents
    }
    agents {
      agentId
      agentName
      openItemCount
      oldestDueDate
      buckets {
        currentCents
        oneToThirtyCents
        thirtyOneToSixtyCents
        sixtyOneToNinetyCents
        overNinetyCents
        unappliedCreditCents
        totalCents
      }
    }
    defaultedDueDateCount
    intercompany {
      eventId
      entityId
      agentId
      occurredOn
      documentNumber
      description
      originalCents
      settledCents
      openCents
      currency
      dueDate
      dueDateBasis
      daysPastDue
      bucket
    }
    pairs {
      creditorEntityId
      debtorEntityId
      receivableCents
      payableCents
      differenceCents
    }
    tieOuts {
      entityId
      accounts {
        elementId
        code
        name
      }
      controlBalanceCents
      openItemsCents
      pendingCloseCents
      differenceCents
    }
  }
}
"""

CLASSIFICATION_STATS_GQL = """
query ClassificationStats($period: String!, $entityId: String) {
  classificationStats(period: $period, entityId: $entityId) {
    period
    entityId
    lines
    accepted
    overridden
    unsuggested
    split
    unstamped
    humanChoiceShare
    openLines
    bySource {
      source
      lines
      accepted
      overridden
      unsuggested
      split
    }
  }
}
"""

DISCHARGE_CANDIDATES_GQL = """
query DischargeCandidates($eventId: String!) {
  dischargeCandidates(eventId: $eventId) {
    eventId
    kind
    amountCents
    classifiedToControl
    candidates {
      eventId
      entityId
      agentId
      occurredOn
      documentNumber
      description
      originalCents
      settledCents
      openCents
      currency
      dueDate
      dueDateBasis
      daysPastDue
      bucket
      accounts {
        elementId
        code
        name
      }
    }
  }
}
"""

FLOW_CANDIDATES_GQL = """
query FlowCandidates($entityId: String) {
  flowCandidates(entityId: $entityId) {
    elementId
    qname
    name
    activity
  }
}
"""

GET_INFORMATION_BLOCK_GQL = """
query GetInformationBlock($id: ID!, $scenarioId: String, $series: Boolean! = false, $seriesHistory: Int, $seriesForecast: Int, $entityId: String) {
  informationBlock(
    id: $id
    scenarioId: $scenarioId
    series: $series
    seriesHistory: $seriesHistory
    seriesForecast: $seriesForecast
    entityId: $entityId
  ) {
    id
    blockType
    name
    displayName
    category
    taxonomyId
    taxonomyName
    entityId
    informationModel {
      conceptArrangement
      memberArrangement
    }
    artifact {
      topic
      rendererNote
      template
      mechanics
    }
    elements {
      id
      qname
      name
      code
      elementType
      isAbstract
      isMonetary
      balanceType
      periodType
    }
    connections {
      id
      fromElementId
      toElementId
      associationType
      arcrole
      orderValue
      weight
    }
    facts {
      id
      elementId
      value
      textValue
      factType
      contentType
      periodStart
      periodEnd
      periodType
      unit
      factScope
      factSetId
      provenance
      frozenAt
    }
    rules {
      id
      ruleCategory
      rulePattern
      ruleCheckKind
      ruleExpression
      ruleMessage
      ruleSeverity
      ruleOrigin
      ruleTarget {
        targetKind
        targetRefId
      }
      ruleVariables {
        variableName
        variableQname
      }
    }
    factSet {
      id
      structureId
      periodStart
      periodEnd
      factsetType
      entityId
      reportId
      scenarioId
      provenance
    }
    verificationResults {
      id
      ruleId
      structureId
      factSetId
      status
      message
      periodStart
      periodEnd
      evaluatedAt
    }
    verificationSummary {
      total
      passed
      failed
      errored
      skipped
      byCategory {
        category
        total
        passed
        failed
        errored
        skipped
      }
    }
    view {
      rendering {
        rows {
          elementId
          elementQname
          elementName
          classification
          balanceType
          itemType
          values
          textValue
          isSubtotal
          depth
        }
        periods {
          start
          end
          label
          forecast
        }
        validation {
          passed
          checks
          failures
          warnings
        }
        unmappedCount
      }
      chart {
        panels {
          label
          itemType
          kind
          series {
            key
            elementId
            label
          }
        }
      }
    }
  }
}
"""

GET_LEDGER_ACCOUNT_REGISTER_GQL = """
query GetLedgerAccountRegister($accountId: String!, $startDate: Date, $endDate: Date, $entityId: String, $dimensionType: String, $dimensionMemberId: String, $flowElementId: String, $includeDrafts: Boolean! = false, $after: String, $limit: Int) {
  accountRegister(
    accountId: $accountId
    startDate: $startDate
    endDate: $endDate
    entityId: $entityId
    dimensionType: $dimensionType
    dimensionMemberId: $dimensionMemberId
    flowElementId: $flowElementId
    includeDrafts: $includeDrafts
    after: $after
    limit: $limit
  ) {
    account {
      id
      code
      name
      balanceType
      trait
      temporary
    }
    entityId
    startDate
    endDate
    openingFrom
    openingBalance
    totalDebits
    totalCredits
    closingBalance
    lineCount
    pageOpeningBalance
    nextCursor
    sliced
    draftsTruncated
    lines {
      lineId
      entryId
      entryNumber
      postingDate
      entryType
      provenance
      status
      memo
      description
      debit
      credit
      balance
      triggeredByEventId
      triggeredByEventType
      reversalOf
      reversedBy
      agentId
      agentName
      flowElementId
      dimensions {
        id
        dimensionType
        name
      }
    }
    drafts {
      lineId
      entryId
      entryNumber
      postingDate
      entryType
      provenance
      status
      memo
      description
      debit
      credit
      balance
      triggeredByEventId
      triggeredByEventType
      reversalOf
      reversedBy
      agentId
      agentName
      flowElementId
      dimensions {
        id
        dimensionType
        name
      }
    }
  }
}
"""

GET_LEDGER_ACCOUNT_ROLLUPS_GQL = """
query GetLedgerAccountRollups($mappingId: String, $startDate: Date, $endDate: Date, $entityId: String) {
  accountRollups(
    mappingId: $mappingId
    startDate: $startDate
    endDate: $endDate
    entityId: $entityId
  ) {
    mappingId
    mappingName
    totalMapped
    totalUnmapped
    groups {
      reportingElementId
      reportingName
      reportingQname
      trait
      balanceType
      total
      accounts {
        elementId
        accountName
        accountCode
        totalDebits
        totalCredits
        netBalance
      }
    }
  }
}
"""

GET_LEDGER_ACCOUNT_TREE_GQL = """
query GetLedgerAccountTree($entityId: String) {
  accountTree(entityId: $entityId) {
    totalAccounts
    roots {
      id
      code
      name
      trait
      accountType
      balanceType
      depth
      isActive
      children {
        id
        code
        name
        trait
        accountType
        balanceType
        depth
        isActive
        children {
          id
          code
          name
          trait
          accountType
          balanceType
          depth
          isActive
          children {
            id
            code
            name
            trait
            accountType
            balanceType
            depth
            isActive
          }
        }
      }
    }
  }
}
"""

GET_LEDGER_AGENT_GQL = """
query GetLedgerAgent($id: String!) {
  agent(id: $id) {
    id
    agentType
    name
    legalName
    taxId
    registrationNumber
    duns
    lei
    email
    phone
    address
    source
    externalId
    isActive
    is1099Recipient
    createdAt
    updatedAt
    createdBy
    classification {
      entityId
      elementId
      accountName
      mode
      confirmations
      overrides
      setBy
      setAt
      learnedFrom
    }
    classifications {
      entityId
      elementId
      accountName
      mode
      confirmations
      overrides
      setBy
      setAt
      learnedFrom
    }
  }
}
"""

GET_LEDGER_ALLOCATION_SHARE_GQL = """
query GetLedgerAllocationShare($entityId: String!, $period: String!) {
  allocationShare(entityId: $entityId, period: $period) {
    entityId
    entityName
    period
    consolidationMethod
    ownershipPct
    outsidePct
    monthResult
    proRataAmount
    override {
      period
      amount
      percentage
      basis
      setBy
    }
    effectiveAmount
    closed
  }
}
"""

GET_LEDGER_CLOSING_BOOK_STRUCTURES_GQL = """
query GetLedgerClosingBookStructures($entityId: String) {
  closingBookStructures(entityId: $entityId) {
    hasData
    categories {
      label
      items {
        id
        name
        itemType
        blockType
        reportId
        status
      }
    }
  }
}
"""

GET_LEDGER_ENTITY_GQL = """
query GetLedgerEntity($entityId: String) {
  entity(entityId: $entityId) {
    id
    name
    legalName
    uri
    cik
    ticker
    exchange
    sic
    sicDescription
    category
    stateOfIncorporation
    fiscalYearEnd
    taxId
    lei
    industry
    entityType
    reportingStyleId
    phone
    website
    status
    isParent
    parentEntityId
    ownershipPct
    consolidationMethod
    entityRole
    joinedOn
    leftOn
    isFormer
    source
    sourceId
    sourceGraphId
    connectionId
    addressLine1
    addressCity
    addressState
    addressPostalCode
    addressCountry
    createdAt
    updatedAt
  }
}
"""

GET_LEDGER_EVENT_BLOCK_GQL = """
query GetLedgerEventBlock($id: String!) {
  eventBlock(id: $id) {
    id
    eventType
    eventCategory
    eventClass
    status
    occurredAt
    effectiveAt
    source
    externalId
    externalUrl
    amount
    currency
    description
    metadata
    dimensionIds
    agentId
    resourceType
    resourceElementId
    replacedByEventId
    replacesEventId
    obligatedByEventId
    dischargesEventId
    documentId
    createdAt
    createdBy
    triggeredEntries {
      id
      number
      type
      status
      postingDate
      memo
      provenance
      totalDebit
      totalCredit
      lineItems {
        id
        accountId
        accountName
        accountCode
        debitAmount
        creditAmount
        description
        lineOrder
      }
    }
  }
}
"""

GET_LEDGER_EVENT_HANDLER_GQL = """
query GetLedgerEventHandler($id: String!) {
  eventHandler(id: $id) {
    id
    name
    description
    eventType
    eventCategory
    matchSource
    matchAgentType
    matchResourceType
    matchMetadataExpression
    transactionTemplate
    priority
    isActive
    origin
    suggestedBy
    confidence
    approvedBy
    approvedAt
    awaitingApproval
    createdAt
    updatedAt
    createdBy
  }
}
"""

GET_LEDGER_FISCAL_CALENDAR_GQL = """
query GetLedgerFiscalCalendar($entityId: String) {
  fiscalCalendar(entityId: $entityId) {
    graphId
    entityId
    fiscalYearStartMonth
    closedThrough
    closeTarget
    gapPeriods
    catchUpSequence
    closeableNow
    blockers
    pendingObligationCount
    pendingObligationSample {
      eventId
      scheduleId
      scheduleName
      period
    }
    earliestPendingPeriod
    strandedObligationCount
    strandedObligationSample {
      eventId
      scheduleId
      scheduleName
      period
    }
    reconcilingItemCount
    reconcilingItemSample
    unpostedSourceEventCount
    unpostedSourceEventSample
    unreconciledAccountCount
    unreconciledAccountSample
    scheduleMismatchCount
    scheduleMismatchSample
    heldBankLineCount
    heldBankLineSample
    settlementOffAccountCount
    settlementOffAccountSample
    unmappedAccountCount
    unmappedAccountSample
    groupOpenEntities
    groupPendingAdjustments
    groupUnexplained
    groupNotFooting
    syncStaleDays
    lastCloseAt
    initializedAt
    lastSyncAt
    periods {
      name
      startDate
      endDate
      status
      closedAt
    }
  }
}
"""

GET_LEDGER_MAPPED_TRIAL_BALANCE_GQL = """
query GetLedgerMappedTrialBalance($mappingId: String!, $startDate: Date, $endDate: Date) {
  mappedTrialBalance(
    mappingId: $mappingId
    startDate: $startDate
    endDate: $endDate
  ) {
    mappingId
    totalDebits
    totalCredits
    rows {
      reportingElementId
      qname
      reportingName
      trait
      balanceType
      totalDebits
      totalCredits
      netBalance
      partOf
    }
  }
}
"""

GET_LEDGER_MAPPING_GQL = """
query GetLedgerMapping($mappingId: String!) {
  mapping(mappingId: $mappingId) {
    id
    name
    blockType
    taxonomyId
    totalAssociations
    associations {
      id
      structureId
      fromElementId
      fromElementName
      fromElementQname
      toElementId
      toElementName
      toElementQname
      associationType
      orderValue
      weight
      confidence
      suggestedBy
      approvedBy
    }
  }
}
"""

GET_LEDGER_MAPPING_COVERAGE_GQL = """
query GetLedgerMappingCoverage($mappingId: String!) {
  mappingCoverage(mappingId: $mappingId) {
    mappingId
    totalCoaElements
    mappedCount
    unmappedCount
    coveragePercent
    highConfidence
    mediumConfidence
    lowConfidence
    unreachableCount
    unreachable {
      coaElementId
      coaQname
      coaCode
      coaName
      targetElementId
      targetQname
      targetName
    }
  }
}
"""

GET_LEDGER_PERIOD_CLOSE_STATUS_GQL = """
query GetLedgerPeriodCloseStatus($periodStart: Date!, $periodEnd: Date!, $entityId: String) {
  periodCloseStatus(
    periodStart: $periodStart
    periodEnd: $periodEnd
    entityId: $entityId
  ) {
    fiscalPeriodStart
    fiscalPeriodEnd
    periodStatus
    totalDraft
    totalPosted
    schedules {
      structureId
      structureName
      amount
      status
      entryId
      reversalEntryId
      reversalStatus
    }
  }
}
"""

GET_LEDGER_PERIOD_DRAFTS_GQL = """
query GetLedgerPeriodDrafts($period: String!, $entityId: String) {
  periodDrafts(period: $period, entityId: $entityId) {
    period
    periodStart
    periodEnd
    draftCount
    totalDebit
    totalCredit
    allBalanced
    qbWritebackConnectionId
    qbWritePolicy
    qbPublishCount
    localOnlyCount
    drafts {
      entryId
      postingDate
      type
      memo
      provenance
      sourceStructureId
      sourceStructureName
      totalDebit
      totalCredit
      balanced
      willPublishToQb
      lineItems {
        lineItemId
        elementId
        elementCode
        elementName
        debitAmount
        creditAmount
        description
      }
    }
  }
}
"""

GET_LEDGER_PUBLISH_LIST_GQL = """
query GetLedgerPublishList($listId: String!) {
  publishList(listId: $listId) {
    id
    name
    description
    memberCount
    createdBy
    createdAt
    updatedAt
    members {
      id
      targetGraphId
      targetGraphName
      targetOrgName
      addedBy
      addedAt
    }
  }
}
"""

GET_LEDGER_REPORT_GQL = """
query GetLedgerReport($reportId: String!) {
  report(reportId: $reportId) {
    id
    entityId
    name
    taxonomyId
    generationStatus
    periodType
    periodStart
    periodEnd
    comparative
    mappingId
    aiGenerated
    createdAt
    lastGenerated
    entityName
    filingStatus
    filedAt
    filedBy
    supersedesId
    supersededById
    sourceGraphId
    sourceReportId
    sharedAt
    origin
    periods {
      start
      end
      label
    }
    structures {
      id
      name
      blockType
    }
  }
}
"""

GET_LEDGER_REPORT_DOWNLOAD_URL_GQL = """
query GetLedgerReportDownloadUrl($reportId: String!, $format: ReportDownloadFormat = TAVI, $expiresIn: Int = 300) {
  reportDownloadUrl(reportId: $reportId, format: $format, expiresIn: $expiresIn) {
    downloadUrl
    expiresAt
    contentType
    format
    generationCount
  }
}
"""

GET_LEDGER_REPORT_PACKAGE_GQL = """
query GetLedgerReportPackage($reportId: String!) {
  reportPackage(reportId: $reportId) {
    id
    name
    description
    taxonomyId
    periodType
    periodStart
    periodEnd
    generationStatus
    lastGenerated
    filingStatus
    filedAt
    filedBy
    supersedesId
    supersededById
    sourceGraphId
    sourceReportId
    sharedAt
    origin
    entityName
    aiGenerated
    createdAt
    createdBy
    items {
      factSetId
      structureId
      displayOrder
      block {
        id
        blockType
        name
        displayName
        category
        taxonomyId
        taxonomyName
        entityId
        informationModel {
          conceptArrangement
          memberArrangement
        }
        artifact {
          topic
          rendererNote
          template
          mechanics
        }
        elements {
          id
          qname
          name
          code
          elementType
          isAbstract
          isMonetary
          balanceType
          periodType
        }
        connections {
          id
          fromElementId
          toElementId
          associationType
          arcrole
          orderValue
          weight
        }
        facts {
          id
          elementId
          value
          textValue
          factType
          contentType
          periodStart
          periodEnd
          periodType
          unit
          factScope
          factSetId
          provenance
          frozenAt
        }
        rules {
          id
          ruleCategory
          rulePattern
          ruleCheckKind
          ruleExpression
          ruleMessage
          ruleSeverity
          ruleOrigin
          ruleTarget {
            targetKind
            targetRefId
          }
          ruleVariables {
            variableName
            variableQname
          }
        }
        factSet {
          id
          structureId
          periodStart
          periodEnd
          factsetType
          entityId
          reportId
          scenarioId
          provenance
        }
        verificationResults {
          id
          ruleId
          structureId
          factSetId
          status
          message
          periodStart
          periodEnd
          evaluatedAt
        }
        verificationSummary {
          total
          passed
          failed
          errored
          skipped
          byCategory {
            category
            total
            passed
            failed
            errored
            skipped
          }
        }
        view {
          rendering {
            rows {
              elementId
              elementQname
              elementName
              classification
              balanceType
              itemType
              values
              textValue
              isSubtotal
              depth
            }
            periods {
              start
              end
              label
              forecast
            }
            validation {
              passed
              checks
              failures
              warnings
            }
            unmappedCount
          }
          chart {
            panels {
              label
              itemType
              kind
              series {
                key
                elementId
                label
              }
            }
          }
        }
      }
    }
  }
}
"""

GET_LEDGER_REPORTING_TAXONOMY_GQL = """
query GetLedgerReportingTaxonomy {
  reportingTaxonomy {
    id
    name
    description
    taxonomyType
    version
    standard
    namespaceUri
    isShared
    isActive
    isLocked
    sourceTaxonomyId
    targetTaxonomyId
  }
}
"""

GET_LEDGER_STATEMENT_GQL = """
query GetLedgerStatement($reportId: String!, $blockType: String!) {
  statement(reportId: $reportId, blockType: $blockType) {
    reportId
    structureId
    structureName
    blockType
    unmappedCount
    periods {
      start
      end
      label
    }
    rows {
      elementId
      elementQname
      elementName
      trait
      values
      isSubtotal
      depth
    }
    validation {
      passed
      checks
      failures
      warnings
    }
  }
}
"""

GET_LEDGER_SUMMARY_GQL = """
query GetLedgerSummary($entityId: String) {
  summary(entityId: $entityId) {
    graphId
    entityId
    accountCount
    transactionCount
    entryCount
    lineItemCount
    earliestTransactionDate
    latestTransactionDate
    connectionCount
    lastSyncAt
  }
}
"""

GET_LEDGER_TRANSACTION_GQL = """
query GetLedgerTransaction($transactionId: String!) {
  transaction(transactionId: $transactionId) {
    id
    number
    type
    category
    amount
    currency
    date
    dueDate
    merchantName
    referenceNumber
    description
    source
    sourceId
    status
    postedAt
    entries {
      id
      number
      type
      postingDate
      memo
      status
      postedAt
      lineItems {
        id
        accountId
        accountName
        accountCode
        debitAmount
        creditAmount
        description
        lineOrder
        flowQname
        dimensions {
          id
          dimensionType
          name
        }
      }
    }
  }
}
"""

GET_LEDGER_TRIAL_BALANCE_GQL = """
query GetLedgerTrialBalance($startDate: Date, $endDate: Date, $entityId: String, $dimensionType: String, $dimensionMemberId: String) {
  trialBalance(
    startDate: $startDate
    endDate: $endDate
    entityId: $entityId
    dimensionType: $dimensionType
    dimensionMemberId: $dimensionMemberId
  ) {
    totalDebits
    totalCredits
    sliced
    rows {
      accountId
      accountCode
      accountName
      trait
      accountType
      totalDebits
      totalCredits
      netBalance
    }
  }
}
"""

LIST_CHART_TEMPLATES_GQL = """
query ListChartTemplates {
  chartTemplates {
    key
    displayName
    description
    accountCount
  }
}
"""

LIST_INDUSTRIES_GQL = """
query ListIndustries {
  industries {
    id
    parentId
    level
    label
    path
    carried
    replacedBy
  }
}
"""

LIST_INFORMATION_BLOCK_SUMMARIES_GQL = """
query ListInformationBlockSummaries($blockType: String, $category: String, $limit: Int, $offset: Int, $scenarioId: String, $entityId: String) {
  informationBlockSummaries(
    blockType: $blockType
    category: $category
    limit: $limit
    offset: $offset
    scenarioId: $scenarioId
    entityId: $entityId
  ) {
    id
    blockType
    name
    displayName
    category
    taxonomyId
    taxonomyName
    entityId
    factCount
    connectionCount
  }
}
"""

LIST_INFORMATION_BLOCKS_GQL = """
query ListInformationBlocks($blockType: String, $category: String, $limit: Int, $offset: Int, $scenarioId: String, $entityId: String) {
  informationBlocks(
    blockType: $blockType
    category: $category
    limit: $limit
    offset: $offset
    scenarioId: $scenarioId
    entityId: $entityId
  ) {
    id
    blockType
    name
    displayName
    category
    taxonomyId
    taxonomyName
    entityId
    informationModel {
      conceptArrangement
      memberArrangement
    }
    artifact {
      topic
      rendererNote
      template
      mechanics
    }
    elements {
      id
      qname
      name
      code
      elementType
      isAbstract
      isMonetary
      balanceType
      periodType
    }
    connections {
      id
      fromElementId
      toElementId
      associationType
      arcrole
      orderValue
      weight
    }
    facts {
      id
      elementId
      value
      textValue
      factType
      contentType
      periodStart
      periodEnd
      periodType
      unit
      factScope
      factSetId
      provenance
      frozenAt
    }
    rules {
      id
      ruleCategory
      rulePattern
      ruleCheckKind
      ruleExpression
      ruleMessage
      ruleSeverity
      ruleOrigin
      ruleTarget {
        targetKind
        targetRefId
      }
      ruleVariables {
        variableName
        variableQname
      }
    }
    factSet {
      id
      structureId
      periodStart
      periodEnd
      factsetType
      entityId
      reportId
      scenarioId
      provenance
    }
    verificationResults {
      id
      ruleId
      structureId
      factSetId
      status
      message
      periodStart
      periodEnd
      evaluatedAt
    }
    verificationSummary {
      total
      passed
      failed
      errored
      skipped
      byCategory {
        category
        total
        passed
        failed
        errored
        skipped
      }
    }
    view {
      rendering {
        rows {
          elementId
          elementQname
          elementName
          classification
          balanceType
          itemType
          values
          textValue
          isSubtotal
          depth
        }
        periods {
          start
          end
          label
          forecast
        }
        validation {
          passed
          checks
          failures
          warnings
        }
        unmappedCount
      }
      chart {
        panels {
          label
          itemType
          kind
          series {
            key
            elementId
            label
          }
        }
      }
    }
  }
}
"""

LIST_LEDGER_ACCOUNTS_GQL = """
query ListLedgerAccounts($classification: String, $isActive: Boolean, $limit: Int! = 100, $offset: Int! = 0, $entityId: String) {
  accounts(
    classification: $classification
    isActive: $isActive
    limit: $limit
    offset: $offset
    entityId: $entityId
  ) {
    accounts {
      id
      code
      name
      description
      trait
      subClassification
      balanceType
      parentId
      depth
      currency
      isActive
      isPlaceholder
      accountType
      externalId
      externalSource
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_LEDGER_AGENTS_GQL = """
query ListLedgerAgents($agentType: String, $source: String, $isActive: Boolean = true, $limit: Int! = 50, $offset: Int! = 0) {
  agents(
    agentType: $agentType
    source: $source
    isActive: $isActive
    limit: $limit
    offset: $offset
  ) {
    id
    agentType
    name
    legalName
    taxId
    registrationNumber
    duns
    lei
    email
    phone
    address
    source
    externalId
    isActive
    is1099Recipient
    createdAt
    updatedAt
    createdBy
    classification {
      entityId
      elementId
      accountName
      mode
      confirmations
      overrides
      setBy
      setAt
      learnedFrom
    }
    classifications {
      entityId
      elementId
      accountName
      mode
      confirmations
      overrides
      setBy
      setAt
      learnedFrom
    }
  }
}
"""

LIST_LEDGER_ALLOCATION_OVERRIDES_GQL = """
query ListLedgerAllocationOverrides($entityId: String!) {
  allocationOverrides(entityId: $entityId) {
    entityId
    overrides {
      period
      amount
      percentage
      basis
      setBy
    }
  }
}
"""

LIST_LEDGER_BANK_ACCOUNTS_GQL = """
query ListLedgerBankAccounts($entityId: String) {
  bankAccounts(entityId: $entityId) {
    total
    accounts {
      id
      code
      name
      kind
      balanceType
      isActive
      entityId
      entityName
      source
      connectionId
      institution
      feedAccountId
      feedAccountName
      feedAccountKind
      connectionStatus
      lastSyncAt
      lastSyncStatus
    }
  }
}
"""

LIST_LEDGER_BLOCKED_SOURCE_GRAPHS_GQL = """
query ListLedgerBlockedSourceGraphs($limit: Int! = 100, $offset: Int! = 0) {
  blockedSourceGraphs(limit: $limit, offset: $offset) {
    blockedSourceGraphs {
      id
      sourceGraphId
      sourceGraphName
      blockedBy
      blockedAt
      reason
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_LEDGER_DIMENSIONS_GQL = """
query ListLedgerDimensions($dimensionType: String, $includeInactive: Boolean! = false) {
  dimensions(dimensionType: $dimensionType, includeInactive: $includeInactive) {
    types
    dimensions {
      id
      dimensionType
      name
      value
      source
      isActive
      lineCount
      createdAt
    }
  }
}
"""

LIST_LEDGER_ELEMENTS_GQL = """
query ListLedgerElements($taxonomyId: String, $source: String, $classification: String, $isAbstract: Boolean, $includeInactive: Boolean! = false, $limit: Int! = 100, $offset: Int! = 0) {
  elements(
    taxonomyId: $taxonomyId
    source: $source
    classification: $classification
    isAbstract: $isAbstract
    includeInactive: $includeInactive
    limit: $limit
    offset: $offset
  ) {
    elements {
      id
      code
      name
      description
      qname
      namespace
      trait
      subClassification
      balanceType
      periodType
      isAbstract
      elementType
      source
      taxonomyId
      parentId
      depth
      isActive
      externalId
      externalSource
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_LEDGER_ENTITIES_GQL = """
query ListLedgerEntities($source: String) {
  entities(source: $source) {
    id
    name
    legalName
    ticker
    cik
    industry
    entityType
    status
    isParent
    parentEntityId
    ownershipPct
    consolidationMethod
    entityRole
    joinedOn
    leftOn
    isFormer
    source
    sourceGraphId
    connectionId
    createdAt
    updatedAt
  }
}
"""

LIST_LEDGER_EVENT_BLOCKS_GQL = """
query ListLedgerEventBlocks($eventType: String, $eventCategory: String, $status: String, $agentId: String, $source: String, $externalId: String, $isReconcilingItem: Boolean, $limit: Int! = 50, $offset: Int! = 0, $entityId: String) {
  eventBlocks(
    eventType: $eventType
    eventCategory: $eventCategory
    status: $status
    agentId: $agentId
    source: $source
    externalId: $externalId
    isReconcilingItem: $isReconcilingItem
    limit: $limit
    offset: $offset
    entityId: $entityId
  ) {
    id
    eventType
    eventCategory
    eventClass
    status
    occurredAt
    effectiveAt
    source
    externalId
    externalUrl
    amount
    currency
    description
    metadata
    dimensionIds
    agentId
    resourceType
    resourceElementId
    replacedByEventId
    replacesEventId
    obligatedByEventId
    dischargesEventId
    documentId
    createdAt
    createdBy
  }
}
"""

LIST_LEDGER_EVENT_HANDLERS_GQL = """
query ListLedgerEventHandlers($eventType: String, $isActive: Boolean, $awaitingApproval: Boolean, $limit: Int! = 100, $offset: Int! = 0) {
  eventHandlers(
    eventType: $eventType
    isActive: $isActive
    awaitingApproval: $awaitingApproval
    limit: $limit
    offset: $offset
  ) {
    eventHandlers {
      id
      name
      description
      eventType
      eventCategory
      matchSource
      matchAgentType
      matchResourceType
      matchMetadataExpression
      transactionTemplate
      priority
      isActive
      origin
      suggestedBy
      confidence
      approvedBy
      approvedAt
      awaitingApproval
      createdAt
      updatedAt
      createdBy
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_LEDGER_JOURNAL_ENTRIES_GQL = """
query ListLedgerJournalEntries($startDate: Date, $endDate: Date, $status: String, $type: String, $provenance: String, $transactionId: String, $limit: Int! = 100, $offset: Int! = 0, $entityId: String) {
  journalEntries(
    startDate: $startDate
    endDate: $endDate
    status: $status
    type: $type
    provenance: $provenance
    transactionId: $transactionId
    limit: $limit
    offset: $offset
    entityId: $entityId
  ) {
    entries {
      id
      number
      transactionId
      type
      status
      postingDate
      memo
      provenance
      sourceStructureId
      sourceStructureName
      triggeredByEventId
      triggeredByEventType
      reversalOf
      postedAt
      totalDebit
      totalCredit
      balanced
      lineItems {
        id
        accountId
        accountName
        accountCode
        debitAmount
        creditAmount
        description
        lineOrder
        flowQname
        dimensions {
          id
          dimensionType
          name
        }
      }
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_LEDGER_MAPPINGS_GQL = """
query ListLedgerMappings($entityId: String) {
  mappings(entityId: $entityId) {
    structures {
      id
      name
      description
      blockType
      taxonomyId
      isActive
      framework
      entityId
    }
  }
}
"""

LIST_LEDGER_PUBLISH_LISTS_GQL = """
query ListLedgerPublishLists($limit: Int! = 100, $offset: Int! = 0) {
  publishLists(limit: $limit, offset: $offset) {
    publishLists {
      id
      name
      description
      memberCount
      createdBy
      createdAt
      updatedAt
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_LEDGER_RECONCILIATIONS_GQL = """
query ListLedgerReconciliations($period: String!, $entityId: String) {
  reconciliations(period: $period, entityId: $entityId) {
    period
    asOf
    notes
    reconciliations {
      structureId
      name
      scope
      method
      elementId
      requiredForClose
      materiality
      statementCycle
      period
      asOf
      status
      unreconciledDifference
      accountsCompared
      accountsDifferent
      ledgerBalance
      independentBalance
      balanceAsOf
      components {
        name
        amount
        kind
        postingDate
        entryId
        structureId
        eventId
        documentId
        note
      }
      rollForward {
        statementAsOf
        through
        bankLines
        bankActivity
        bankBalance
        ledgerBalance
        outstanding
        feedBalance
        feedBalanceReadOn
      }
      source
      comparedAt
      factSetId
      comparedBy
      comparedVia
      reviewRequired
      separateReviewer
      reviewedBy
      reviewedAt
      selfReviewed
      differences {
        elementId
        accountCode
        accountName
        sourceAccountId
        statement
        ledgerBalance
        independentBalance
        difference
        status
        asOf
        components {
          name
          amount
          kind
          postingDate
          entryId
          structureId
          eventId
          documentId
          note
        }
        rollForward {
          statementAsOf
          through
          bankLines
          bankActivity
          bankBalance
          ledgerBalance
          outstanding
          feedBalance
          feedBalanceReadOn
        }
      }
    }
  }
}
"""

LIST_LEDGER_REPORT_SHARES_GQL = """
query ListLedgerReportShares($reportId: String, $includeRevoked: Boolean! = false, $limit: Int! = 100, $offset: Int! = 0) {
  reportShares(
    reportId: $reportId
    includeRevoked: $includeRevoked
    limit: $limit
    offset: $offset
  ) {
    reportShares {
      id
      reportId
      targetGraphId
      targetGraphName
      sharedBy
      sharedAt
      revokedAt
      factCount
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_LEDGER_REPORTS_GQL = """
query ListLedgerReports($lifecycle: ReportLifecycle, $entityId: String, $structures: Boolean = false) {
  reports(lifecycle: $lifecycle, entityId: $entityId) {
    reports {
      id
      entityId
      name
      taxonomyId
      generationStatus
      filingStatus
      periodType
      periodStart
      periodEnd
      comparative
      mappingId
      aiGenerated
      createdAt
      lastGenerated
      entityName
      sourceGraphId
      sourceReportId
      sharedAt
      origin
      periods {
        start
        end
        label
      }
      structures @include(if: $structures) {
        id
        name
        blockType
      }
    }
  }
}
"""

LIST_LEDGER_STRUCTURES_GQL = """
query ListLedgerStructures($taxonomyId: String, $blockType: String) {
  structures(taxonomyId: $taxonomyId, blockType: $blockType) {
    structures {
      id
      name
      description
      blockType
      taxonomyId
      isActive
      framework
    }
  }
}
"""

LIST_LEDGER_TAXONOMIES_GQL = """
query ListLedgerTaxonomies($taxonomyType: String) {
  taxonomies(taxonomyType: $taxonomyType) {
    taxonomies {
      id
      name
      description
      taxonomyType
      version
      standard
      namespaceUri
      isShared
      isActive
      isLocked
      sourceTaxonomyId
      targetTaxonomyId
    }
  }
}
"""

LIST_LEDGER_TRANSACTIONS_GQL = """
query ListLedgerTransactions($type: String, $startDate: Date, $endDate: Date, $limit: Int! = 100, $offset: Int! = 0, $entityId: String) {
  transactions(
    type: $type
    startDate: $startDate
    endDate: $endDate
    limit: $limit
    offset: $offset
    entityId: $entityId
  ) {
    transactions {
      id
      number
      type
      category
      amount
      currency
      date
      dueDate
      merchantName
      referenceNumber
      description
      source
      status
    }
    pagination {
      total
      limit
      offset
      hasMore
    }
  }
}
"""

LIST_LEDGER_UNMAPPED_ELEMENTS_GQL = """
query ListLedgerUnmappedElements($mappingId: String) {
  unmappedElements(mappingId: $mappingId) {
    id
    code
    name
    trait
    balanceType
    externalSource
    suggestedTargets {
      elementId
      qname
      name
      confidence
    }
    netsAgainst {
      elementId
      qname
      name
      confidence
    }
  }
}
"""

MAPPING_CANDIDATES_GQL = """
query MappingCandidates($classification: String!, $entityId: String) {
  mappingCandidates(classification: $classification, entityId: $entityId) {
    id
    name
    qname
    trait
  }
}
"""

OPEN_ITEMS_FOR_AGENT_GQL = """
query OpenItemsForAgent($agentId: String!, $kind: String!, $asOf: Date, $entityId: String) {
  openItemsForAgent(
    agentId: $agentId
    kind: $kind
    asOf: $asOf
    entityId: $entityId
  ) {
    eventId
    entityId
    agentId
    occurredOn
    documentNumber
    description
    originalCents
    settledCents
    openCents
    currency
    dueDate
    dueDateBasis
    daysPastDue
    bucket
  }
}
"""

GET_LIBRARY_ELEMENT_GQL = """
query GetLibraryElement($id: ID, $qname: String) {
  libraryElement(id: $id, qname: $qname) {
    id
    qname
    namespace
    name
    trait
    balanceType
    periodType
    isAbstract
    isMonetary
    elementType
    source
    taxonomyId
    parentId
    labels {
      role
      language
      text
    }
    references {
      refType
      citation
      uri
    }
  }
}
"""

GET_LIBRARY_ELEMENT_ARCS_GQL = """
query GetLibraryElementArcs($id: ID!) {
  libraryElementArcs(id: $id) {
    id
    direction
    associationType
    arcrole
    taxonomyId
    taxonomyStandard
    taxonomyName
    structureId
    structureName
    peer {
      id
      qname
      name
      trait
      source
    }
  }
}
"""

GET_LIBRARY_ELEMENT_CLASSIFICATIONS_GQL = """
query GetLibraryElementClassifications($id: ID!) {
  libraryElementClassifications(id: $id) {
    category
    identifier
    name
    isPrimary
  }
}
"""

GET_LIBRARY_ELEMENT_EQUIVALENTS_GQL = """
query GetLibraryElementEquivalents($id: ID!) {
  libraryElementEquivalents(id: $id) {
    element {
      id
      qname
      name
      trait
      source
    }
    equivalents {
      id
      qname
      name
      trait
      source
    }
  }
}
"""

GET_LIBRARY_TAXONOMY_GQL = """
query GetLibraryTaxonomy($id: ID, $standard: String, $version: String, $includeElementCount: Boolean! = false) {
  libraryTaxonomy(
    id: $id
    standard: $standard
    version: $version
    includeElementCount: $includeElementCount
  ) {
    id
    name
    description
    standard
    version
    namespaceUri
    taxonomyType
    isShared
    isActive
    isLocked
    elementCount
  }
}
"""

LIST_LIBRARY_ELEMENTS_GQL = """
query ListLibraryElements($taxonomyId: ID, $source: String, $classification: String, $activityType: String, $elementType: String, $isAbstract: Boolean, $limit: Int! = 50, $offset: Int! = 0, $includeLabels: Boolean! = false, $includeReferences: Boolean! = false) {
  libraryElements(
    taxonomyId: $taxonomyId
    source: $source
    classification: $classification
    activityType: $activityType
    elementType: $elementType
    isAbstract: $isAbstract
    limit: $limit
    offset: $offset
    includeLabels: $includeLabels
    includeReferences: $includeReferences
  ) {
    id
    qname
    namespace
    name
    trait
    balanceType
    periodType
    isAbstract
    isMonetary
    elementType
    source
    taxonomyId
    parentId
    labels @include(if: $includeLabels) {
      role
      language
      text
    }
    references @include(if: $includeReferences) {
      refType
      citation
      uri
    }
  }
}
"""

LIST_LIBRARY_STRUCTURES_GQL = """
query ListLibraryStructures($taxonomyId: ID, $blockType: String) {
  libraryStructures(taxonomyId: $taxonomyId, blockType: $blockType) {
    id
    name
    blockType
    taxonomyId
    roleUri
    isActive
  }
}
"""

LIST_LIBRARY_TAXONOMIES_GQL = """
query ListLibraryTaxonomies($standard: String, $includeElementCount: Boolean! = false) {
  libraryTaxonomies(
    standard: $standard
    includeElementCount: $includeElementCount
  ) {
    id
    name
    description
    standard
    version
    namespaceUri
    taxonomyType
    isShared
    isActive
    isLocked
    elementCount
  }
}
"""

LIST_LIBRARY_TAXONOMY_ARCS_GQL = """
query ListLibraryTaxonomyArcs($taxonomyId: ID!, $associationType: String, $structureId: ID, $limit: Int! = 200, $offset: Int! = 0) {
  libraryTaxonomyArcCount(
    taxonomyId: $taxonomyId
    associationType: $associationType
    structureId: $structureId
  )
  libraryTaxonomyArcs(
    taxonomyId: $taxonomyId
    associationType: $associationType
    structureId: $structureId
    limit: $limit
    offset: $offset
  ) {
    id
    structureId
    structureName
    fromElementId
    fromElementQname
    fromElementName
    fromElementTrait
    fromElementIsAbstract
    toElementId
    toElementQname
    toElementName
    toElementTrait
    toElementIsAbstract
    associationType
    arcrole
    orderValue
    weight
  }
}
"""

SEARCH_LIBRARY_ELEMENTS_GQL = """
query SearchLibraryElements($query: String!, $source: String, $limit: Int! = 50) {
  searchLibraryElements(query: $query, source: $source, limit: $limit) {
    id
    qname
    namespace
    name
    trait
    balanceType
    periodType
    isAbstract
    isMonetary
    elementType
    source
    taxonomyId
    parentId
    labels {
      role
      language
      text
    }
    references {
      refType
      citation
      uri
    }
  }
}
"""
