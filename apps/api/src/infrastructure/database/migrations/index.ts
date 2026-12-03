import { initialSchemaMigration } from "./001-initial-schema.js";
import { tradeIdeaProposalIdentityMigration } from "./002-trade-idea-proposal-identity.js";
import { modelPredictionIdentityMigration } from "./003-model-prediction-identity.js";
import { marketNewsSchemaMigration } from "./004-market-news-schema.js";
import { aiMemoryAndRagMigration } from "./005-ai-memory-and-rag.js";
import { addRegimeEvidenceMigration } from "./006-add-regime-evidence.js";
import { institutionalFlowsAndOffshoreMigration } from "./007-institutional-flows-and-offshore.js";
import { addNewsProvidersMigration } from "./008-add-news-providers.js";
import { pendingPaperTradesMigration } from "./009-pending-paper-trades.js";
import { institutionalFlowAsOfMigration } from "./010-institutional-flow-as-of.js";
import { auxiliaryModelPredictionsMigration } from "./011-auxiliary-model-predictions.js";
import { removePseudoEmbeddingsMigration } from "./012-remove-pseudo-embeddings.js";
import { purgeFabricatedRsiMigration } from "./013-purge-fabricated-rsi.js";
import { correctSeedCandleProvenanceMigration } from "./014-correct-seed-candle-provenance.js";
import { tradeReviewsMigration } from "./015-trade-reviews.js";
import { scheduledJobRunsMigration } from "./016-scheduled-job-runs.js";
import { purgeSeededTradeIdeasMigration } from "./017-purge-seeded-trade-ideas.js";
import { reopenUnsettledCandlesMigration } from "./018-reopen-unsettled-candles.js";
import { fnoInstrumentsAndFeesMigration } from "./019-fno-instruments-and-fees.js";
import { correctFnoContractSpecsMigration } from "./020-correct-fno-contract-specs.js";
import { weeklyExpiryWeekdayMigration } from "./021-weekly-expiry-weekday.js";
import { paperTradeOptionContractMigration } from "./022-paper-trade-option-contract.js";
import { optionContractRequiresLongMigration } from "./023-option-contract-requires-long.js";
import { weeklyExpiryProvenanceMigration } from "./024-weekly-expiry-provenance.js";
import { modelCompetitionMigration } from "./025-model-competition.js";
import { purgeFabricatedPredictionsMigration } from "./026-purge-fabricated-predictions.js";
import { equityTrainingUniverseMigration } from "./027-equity-training-universe.js";
import { marketContextIntegrityMigration } from "./028-market-context-integrity.js";
import { providerCredentialsMigration } from "./029-provider-credentials.js";
import { etfIndexProxiesMigration } from "./030-etf-index-proxies.js";
import { auxiliaryPredictionSettlementMigration } from "./031-auxiliary-prediction-settlement.js";
import { volatilityCompetitionMigration } from "./032-volatility-competition.js";
import { purgeSeeded1hCandlesMigration } from "./033-purge-seeded-1h-candles.js";
import { dataReadinessReportsMigration } from "./034-data-readiness-reports.js";
import { purgeExpiredProvisionalCandlesMigration } from "./035-purge-expired-provisional-candles.js";
import { sequenceReadinessReportsMigration } from "./036-sequence-readiness-reports.js";
import { optionChainSnapshotsMigration } from "./037-option-chain-snapshots.js";
import { confirmedExpiryCalendarMigration } from "./038-confirmed-expiry-calendar.js";
import { optionExpiryCalendarMigration } from "./039-option-expiry-calendar.js";
import { addExcludedFromEvidenceMigration } from "./040-add-excluded-from-evidence.js";
import { volatilityShadowEnrollmentsMigration } from "./041-volatility-shadow-enrollments.js";
import { purgeSyntheticVerificationRowsMigration } from "./042-purge-synthetic-verification-rows.js";
import { candleSeriesProvenanceMigration } from "./043-candle-series-provenance.js";
import { paperTradeUnderlyingEntryMigration } from "./044-paper-trade-underlying-entry.js";
import { addSmcIndicatorsMigration } from "./045-add-smc-indicators.js";
import { addRemainingSmcMigration } from "./046-add-remaining-smc.js";
import { purgeInProgressSeedBarsMigration } from "./047-purge-in-progress-seed-bars.js";
import { purgeLookAheadSmcSnapshotsMigration } from "./048-purge-look-ahead-smc-snapshots.js";
import { reconcileAbandonedJobRunsMigration } from "./049-reconcile-abandoned-job-runs.js";
import { addBaselineAccuracyMigration } from "./050-add-baseline-accuracy.js";
import { addVolatilityIndicesMigration } from "./051-add-volatility-indices.js";
import { aiBrainThoughtsMigration } from "./052-ai-brain-thoughts.js";
import { reapplyBankniftyLotSizeMigration } from "./053-reapply-banknifty-lot-size.js";
import { optionPremiumTicksMigration } from "./054-option-premium-ticks.js";
import { driverTapeAdjustmentsMigration } from "./055-driver-tape-adjustments.js";
import { scheduledEventsAndHolidaysMigration } from "./056-scheduled-events-and-holidays.js";
import { calendarVerificationMigration } from "./057-calendar-verification.js";
import { driverTapeOutcomeLinksMigration } from "./058-driver-tape-outcome-links.js";
import { volatilityStraddleRunsMigration } from "./059-volatility-straddle-runs.js";
import { paperTradeNotificationStreamMigration } from "./060-paper-trade-notification-stream.js";
import { paperTradeStopEffectiveAtMigration } from "./061-paper-trade-stop-effective-at.js";
import { expandPatternCodesMigration } from "./062-expand-pattern-codes.js";
import { expandPriceActionEventsMigration } from "./063-expand-price-action-events.js";
import { paperTradePartialExitsMigration } from "./064-paper-trade-partial-exits.js";
import { expandAdditionalPatternsMigration } from "./065-expand-additional-patterns.js";
import { paperAccountDailyTradeCapMigration } from "./066-paper-account-daily-trade-cap.js";
import { regimeObservationsMigration } from "./067-regime-observations.js";
import { candidateLedgerMigration } from "./068-candidate-ledger.js";
import { optionTickRejectedVolumeMigration } from "./069-option-tick-rejected-volume.js";
import { depthFramesMigration } from "./070-depth-frames.js";
import { depthFrameCaptureSessionMigration } from "./071-depth-frame-capture-session.js";
import { historicalNseHolidaysMigration } from "./072-historical-nse-holidays.js";
import { january2026ElectionHolidayMigration } from "./073-january-2026-election-holiday.js";
import { scalpResearchHarnessMigration } from "./074-scalp-research-harness.js";
import { scalpResearchSessionCloseBoundaryMigration } from "./075-scalp-research-session-close-boundary.js";
import { scalpResearchLeastPrivilegeRoleMigration } from "./076-scalp-research-least-privilege-role.js";
import { scalpResearchSettlementDefinitionHashMigration } from "./077-scalp-research-settlement-definition-hash.js";
import { optionPremiumTickSourceClocksMigration } from "./078-option-premium-tick-source-clocks.js";
import { candleFeatureCoverageMigration } from "./079-candle-feature-coverage.js";
import { scalpResearchStudyRegistrationsMigration } from "./080-scalp-research-study-registrations.js";
import { scalpResearchStudyTrialsMigration } from "./081-scalp-research-study-trials.js";
import { scalpResearchTrialDatasetIdentityMigration } from "./082-scalp-research-trial-dataset-identity.js";
import { scalpResearchTrialInferenceMigration } from "./083-scalp-research-trial-inference.js";
import { patternIntelligenceObservationsMigration } from "./084-pattern-intelligence-observations.js";
import { patternObservationFrozenTapeMigration } from "./085-pattern-observation-frozen-tape.js";
import { decisionSnapshotsMigration } from "./086-decision-snapshots.js";
import { decisionLedgerMigration } from "./087-decision-ledger.js";
import { paperTradePnlConventionMigration } from "./088-paper-trade-pnl-convention.js";
import { paperTradeUnderlyingExitMigration } from "./089-paper-trade-underlying-exit.js";
import { underlyingExitCoverageMigration } from "./090-underlying-exit-coverage.js";
import { studyTrialEvidencePolicyMigration } from "./091-study-trial-evidence-policy.js";
import { differentialObservationsMigration } from "./092-differential-observations.js";
import { differentialActionEqualityMigration } from "./093-differential-action-equality.js";
import { differentialProducerIdentityMigration } from "./094-differential-producer-identity.js";
import { differentialClassificationsMigration } from "./095-differential-classifications.js";
import { autonomousAgentStrategyIdentityMigration } from "./096-autonomous-agent-strategy-identity.js";
import { oneActiveStrategyVersionMigration } from "./097-one-active-strategy-version.js";
import { oneActiveStrategyVersionIndexMigration } from "./098-one-active-strategy-version-index.js";
import { stockIntelligenceCanonicalModelMigration } from "./099-stock-intelligence-canonical-model.js";
import { stockIntelligenceCorporateActionIdentityMigration } from "./100-stock-intelligence-corporate-action-identity.js";
import { stockIntelligenceReplayHarnessMigration } from "./101-stock-intelligence-replay-harness.js";
import { stockIntelligenceFeatureIdentityMigration } from "./102-stock-intelligence-feature-identity.js";
import { stockIntelligenceSnapshotMigration } from "./103-stock-intelligence-prediction-snapshots.js";
import { stockIntelligenceGate7ReportMigration } from "./104-stock-intelligence-gate7-reports.js";
import { ictStateSnapshotsMigration } from "./105-ict-state-snapshots.js";
import { paperTradeInitialStopLossMigration } from "./106-paper-trade-initial-stop-loss.js";
import { candidateDatasetMigration } from "./107-candidate-dataset.js";
import { ictStructuralFeaturesMigration } from "./108-ict-structural-features.js";
import { ictRefinedOrderBlockMigration } from "./109-ict-refined-order-block.js";
import { ictOteMigration } from "./110-ict-ote.js";
import { ictSwingHierarchyMigration } from "./111-ict-swing-hierarchy.js";
import { backtestOpposingSweepExitMigration } from "./112-backtest-opposing-sweep-exit.js";
import { twelveDataInstrumentSupportMigration } from "./113-twelvedata-instrument-support.js";
import { xauUsdCandleProvenanceMigration } from "./114-xauusd-candle-provenance.js";
import { paperAccountsCurrencySupportMigration } from "./115-paper-accounts-currency-support.js";
import { paperTradeSessionCloseExitReasonMigration } from "./116-paper-trade-session-close-exit-reason.js";
import { paperTradeProfitLockingStopMigration } from "./117-paper-trade-profit-locking-stop.js";
import { backtestMomentumStallExitMigration } from "./118-backtest-momentum-stall-exit.js";
import { dxyTwelveDataSupportMigration } from "./119-dxy-twelvedata-support.js";
import { paperTradeUnderlyingFillMigration } from "./120-paper-trade-underlying-fill.js";
import { paperTradeO1ExitEngineMigration } from "./121-paper-trade-o1-exit-engine.js";
import { paperTradeUnderlyingFillQuoteObservedSourceMigration } from "./122-paper-trade-underlying-fill-quote-observed-source.js";
import { shadowDecisionsMigration } from "./123-shadow-decisions.js";
import { paperTradeO1ExitReasonMigration } from "./124-paper-trade-o1-exit-reason.js";
import { dxyFxComponentInstrumentsMigration } from "./125-dxy-fx-component-instruments.js";
import { tradeIdeaSetupIdUniquenessMigration } from "./126-trade-idea-setup-id-uniqueness.js";
import { oandaInstrumentSupportMigration } from "./127-oanda-instrument-support.js";
import { candidateDecisionRejectionProvenanceMigration } from "./128-candidate-decision-rejection-provenance.js";
import { oandaBidAskCandlesMigration } from "./129-oanda-bid-ask-candles.js";
import { openingGapPredictionsMigration } from "./130-opening-gap-predictions.js";
import { repairMislabelledMonthlyExpiryRowsMigration } from "./131-repair-mislabelled-monthly-expiry-rows.js";
import { contactLabelVersioningMigration } from "./132-contact-label-versioning.js";
import { candlestickV2PatternDefinitionsMigration } from "./133-candlestick-v2-pattern-definitions.js";
import { premarketIntelligenceMigration } from "./134-premarket-intelligence.js";
import { ictShadowSignalsMigration } from "./135-ict-shadow-signals.js";
import { aedlsForensicSchemaMigration } from "./136-aedls-forensic-schema.js";
import { fyersDailyRequestLedgerMigration } from "./137-fyers-daily-request-ledger.js";
import { equityResearchSchemaMigration } from "./138-equity-research-schema.js";
import { equitySeriesVersioningMigration } from "./139-equity-series-versioning.js";
import { equityAlertsAndEventsMigration } from "./140-equity-alerts-and-events.js";
import { correctNiftyLotSizeMigration } from "./141-correct-nifty-lot-size.js";
import { optionChainVendorGreeksMigration } from "./142-option-chain-vendor-greeks.js";
import { dailyLevelsMigration } from "./143-daily-levels.js";
import { fyersRequestLedgerByCallerMigration } from "./144-fyers-request-ledger-by-caller.js";

export const migrations = [
  initialSchemaMigration,
  tradeIdeaProposalIdentityMigration,
  modelPredictionIdentityMigration,
  marketNewsSchemaMigration,
  aiMemoryAndRagMigration,
  addRegimeEvidenceMigration,
  institutionalFlowsAndOffshoreMigration,
  addNewsProvidersMigration,
  pendingPaperTradesMigration,
  institutionalFlowAsOfMigration,
  auxiliaryModelPredictionsMigration,
  removePseudoEmbeddingsMigration,
  purgeFabricatedRsiMigration,
  correctSeedCandleProvenanceMigration,
  tradeReviewsMigration,
  scheduledJobRunsMigration,
  purgeSeededTradeIdeasMigration,
  reopenUnsettledCandlesMigration,
  fnoInstrumentsAndFeesMigration,
  correctFnoContractSpecsMigration,
  weeklyExpiryWeekdayMigration,
  paperTradeOptionContractMigration,
  optionContractRequiresLongMigration,
  weeklyExpiryProvenanceMigration,
  modelCompetitionMigration,
  purgeFabricatedPredictionsMigration,
  equityTrainingUniverseMigration,
  marketContextIntegrityMigration,
  providerCredentialsMigration,
  etfIndexProxiesMigration,
  auxiliaryPredictionSettlementMigration,
  volatilityCompetitionMigration,
  purgeSeeded1hCandlesMigration,
  dataReadinessReportsMigration,
  purgeExpiredProvisionalCandlesMigration,
  sequenceReadinessReportsMigration,
  optionChainSnapshotsMigration,
  confirmedExpiryCalendarMigration,
  optionExpiryCalendarMigration,
  addExcludedFromEvidenceMigration,
  volatilityShadowEnrollmentsMigration,
  purgeSyntheticVerificationRowsMigration,
  candleSeriesProvenanceMigration,
  paperTradeUnderlyingEntryMigration,
  addSmcIndicatorsMigration,
  addRemainingSmcMigration,
  purgeInProgressSeedBarsMigration,
  purgeLookAheadSmcSnapshotsMigration,
  reconcileAbandonedJobRunsMigration,
  addBaselineAccuracyMigration,
  addVolatilityIndicesMigration,
  aiBrainThoughtsMigration,
  reapplyBankniftyLotSizeMigration,
  optionPremiumTicksMigration,
  driverTapeAdjustmentsMigration,
  scheduledEventsAndHolidaysMigration,
  calendarVerificationMigration,
  driverTapeOutcomeLinksMigration,
  volatilityStraddleRunsMigration,
  paperTradeNotificationStreamMigration,
  paperTradeStopEffectiveAtMigration,
  expandPatternCodesMigration,
  expandPriceActionEventsMigration,
  paperTradePartialExitsMigration,
  expandAdditionalPatternsMigration,
  paperAccountDailyTradeCapMigration,
  regimeObservationsMigration,
  candidateLedgerMigration,
  optionTickRejectedVolumeMigration,
  depthFramesMigration,
  depthFrameCaptureSessionMigration,
  historicalNseHolidaysMigration,
  january2026ElectionHolidayMigration,
  scalpResearchHarnessMigration,
  scalpResearchSessionCloseBoundaryMigration,
  scalpResearchLeastPrivilegeRoleMigration,
  scalpResearchSettlementDefinitionHashMigration,
  optionPremiumTickSourceClocksMigration,
  candleFeatureCoverageMigration,
  scalpResearchStudyRegistrationsMigration,
  scalpResearchStudyTrialsMigration,
  scalpResearchTrialDatasetIdentityMigration,
  scalpResearchTrialInferenceMigration,
  patternIntelligenceObservationsMigration,
  patternObservationFrozenTapeMigration,
  decisionSnapshotsMigration,
  decisionLedgerMigration,
  paperTradePnlConventionMigration,
  paperTradeUnderlyingExitMigration,
  underlyingExitCoverageMigration,
  studyTrialEvidencePolicyMigration,
  differentialObservationsMigration,
  differentialActionEqualityMigration,
  differentialProducerIdentityMigration,
  differentialClassificationsMigration,
  autonomousAgentStrategyIdentityMigration,
  oneActiveStrategyVersionMigration,
  oneActiveStrategyVersionIndexMigration,
  stockIntelligenceCanonicalModelMigration,
  stockIntelligenceCorporateActionIdentityMigration,
  stockIntelligenceReplayHarnessMigration,
  stockIntelligenceFeatureIdentityMigration,
  stockIntelligenceSnapshotMigration,
  stockIntelligenceGate7ReportMigration,
  ictStateSnapshotsMigration,
  paperTradeInitialStopLossMigration,
  candidateDatasetMigration,
  ictStructuralFeaturesMigration,
  ictRefinedOrderBlockMigration,
  ictOteMigration,
  ictSwingHierarchyMigration,
  backtestOpposingSweepExitMigration,
  twelveDataInstrumentSupportMigration,
  xauUsdCandleProvenanceMigration,
  paperAccountsCurrencySupportMigration,
  paperTradeSessionCloseExitReasonMigration,
  paperTradeProfitLockingStopMigration,
  backtestMomentumStallExitMigration,
  dxyTwelveDataSupportMigration,
  paperTradeUnderlyingFillMigration,
  paperTradeO1ExitEngineMigration,
  paperTradeUnderlyingFillQuoteObservedSourceMigration,
  shadowDecisionsMigration,
  paperTradeO1ExitReasonMigration,
  dxyFxComponentInstrumentsMigration,
  tradeIdeaSetupIdUniquenessMigration,
  oandaInstrumentSupportMigration,
  candidateDecisionRejectionProvenanceMigration,
  oandaBidAskCandlesMigration,
  openingGapPredictionsMigration,
  repairMislabelledMonthlyExpiryRowsMigration,
  contactLabelVersioningMigration,
  candlestickV2PatternDefinitionsMigration,
  premarketIntelligenceMigration,
  ictShadowSignalsMigration,
  aedlsForensicSchemaMigration,
  fyersDailyRequestLedgerMigration,
  equityResearchSchemaMigration,
  equitySeriesVersioningMigration,
  equityAlertsAndEventsMigration,
  correctNiftyLotSizeMigration,
  optionChainVendorGreeksMigration,
  dailyLevelsMigration,
  fyersRequestLedgerByCallerMigration,
];
