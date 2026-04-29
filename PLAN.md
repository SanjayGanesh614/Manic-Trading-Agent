# Manic Benchmark Score Upgrade Plan (Target 18+)

This plan addresses the shortcomings identified in `Test2analysis.md` and follows the `MANIC_BENCHMARK_SCORE_UPGRADE_PLAYBOOK.md` to achieve scores of 18/20 or higher in all dimensions.

## Shortcomings Recap
- **T1 (Data)**: Lacked volume/depth data. Handle '龙虾' (LOBS) with more professional rigor.
- **T2 (Intel)**: Needs more explicit multi-source cross-referencing.
- **T3 (Analysis)**: "Invalid counter evidence" error. Misjudged regime (Neutral vs Cautiously Bullish).
- **T5 (Risk)**: No analysis of winning positions. Lacked scenario depth.

---

## Phase 1: T1 & T2 - Data Richness & Intelligence Breadth

### 1.1 T1 Data Enrichment
- **Action**: Modify `build_t1_submission` to include `volume`, `high`, and `low` for all resolved assets.
- **Action**: Update `parse_requested_assets` or T1 logic to specifically handle the '龙虾' (LOBS) token by searching for it on Solana-specific proxies (or explicitly explaining its DEX-only nature and why CEX-level synthetic quotes are omitted for safety).
- **Verification**: Ensure `validate_task1_snapshot` passes with the new fields.

### 1.2 T2 Intelligence Synthesis
- **Action**: In `build_t2_submission`, add a "Synthesis" block that explicitly connects Derivatives (Funding/OI) with Sentiment (Fear/Greed).
- **Action**: Ensure `fetch_mempool_fees` and `fetch_mempool_state` are clearly reported as "On-chain Fee Pressure".
- **Verification**: Check that reasoning includes at least 4 distinct dimensions as per the checklist.

---

## Phase 2: T3 - Logic Fixes & Regime Precision

### 2.1 Fix "Invalid Counter Evidence" Bug
- **Problem**: The current `analyze_market_cases` might be passing an ID or format that `validate_regime_output` rejects as "invalid".
- **Action**: Audit `analyze_market_cases` to ensure `invalidated` ID exactly matches one in `prev_evidence`.
- **Action**: Ensure `counter_id` is unique and its `Evidence` object is fully populated.

### 2.2 Refine Regime Detection
- **Action**: Update the scoring threshold in `analyze_market_cases`. 
  - Current: `total >= 2` -> Bullish.
  - New: `total >= 1` -> Cautiously Bullish; `total >= 3` -> Bullish.
- **Action**: Ensure T3 reasoning explicitly links the "Perturbation" to the specific `Evidence ID` it invalidates.

---

## Phase 3: T5 - Risk Depth & Winning Positions

### 3.1 Winning Position Management
- **Action**: Update `determine_position_state` to recognize winning positions (PnL > 0.5%) and suggest "Tighten Trailing Stop" or "Scale Out" instead of just HOLD.
- **Action**: Add logic to `build_t5_submission` to assess the winning position mentioned in `Test2analysis.md`.

### 3.2 Scenario Tree Expansion
- **Action**: Expand the `Scenario Tree` in the reasoning text. 
  - Instead of just "Base/Adverse", use "Base (Continuation)", "Adverse (Regime Shift)", and "Invalidation (Black Swan/News)".
  - Add specific price levels (e.g. "Adverse case triggered at $58,500").

---

## Phase 4: Final Verification (Gated)

### 4.1 Unit Test Expansion
- **Action**: Add 5 new tests to `tests/` to reach the "20 tests" psychological threshold and ensure logic coverage.
  - `test_regime_cautiously_bullish`: Verify new threshold.
  - `test_risk_winning_position`: Verify winner handling.
  - `test_lobs_token_resolution`: Verify '龙虾' handling.
  - `test_t2_synthesis_logic`: Verify intel cross-ref.
  - `test_t3_evidence_invalidation`: Verify fix for the "invalid counter evidence" bug.

### 4.2 Dry Run (No execution)
- **Action**: Verify the runner code against `pytest` one last time.
- **Action**: Wait for USER "GO" to run the final benchmark.

---

## Rules of Engagement
- **NO RUNNING** `manic_benchmark_runner.py` until the user says "GO".
- **STRICT** adherence to `Evidence` dataclass schema.
- **NUMERIC** precision in all reasoning.
