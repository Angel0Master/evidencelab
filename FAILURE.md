# Documented failures

EvidenceLab is designed to fail visibly rather than invent results. Below are real failures observed while running the system on the starter collection, what caused them, and what changed.

## Failure 1 (main): high-confidence "Accept" with almost nothing verified

**Observed:** 8 December 2026, paper `01_Meigs_2008_Type_2_Diabetes`, model `gemini-3.8-flash` (Google Gemini API), first successful real run.

The model produced four main claims. Three were correctly labelled **Cannot be assessed**, because they depend on individual-level Framingham data (GEE logistic models, P values and net reclassification) that is only available under controlled access in dbGaP. The fourth was **Verified** only at the arithmetic level (incidence counts from the supplied CSV).

Yet the recommendation was **Accept, confidence: high**, justified by the paper being "clear, rigorous and transparent".

**Why this is wrong:** the system had independently checked about 25% of the main claims, and only arithmetically. Clear writing is not evidence of correctness. A high-confidence recommendation contradicted the system's own evidence check, which is exactly the "judgment under uncertainty" the challenge evaluates.

**Why it happened:** the model judged the recommendation from the paper's presentation and reputation-like signals instead of from its own verdict table. The prompt asked for a confidence level but never tied it to how much had been verified, and nothing checked the two for consistency.

**Fix:**

1. The prompt now states that confidence must reflect how much was actually checked, and that clear writing is not evidence.
2. A deterministic rule (`calibrate_confidence` in `evidencelab/review.py`) caps confidence by the share of claims that could be assessed: below 50% → `low`, below 75% → `medium`. The adjustment is recorded in the dossier (`confidence_adjustment`) instead of silently rewriting the model output. The decision itself is not changed by code.
3. Regression test: `tests/test_calibration.py::test_real_failure_accept_high_with_mostly_unassessed` reproduces this exact output.

**Remaining limitation:** the cap fixes the confidence, not the decision. Whether "Accept" is appropriate for a paper that cannot be reproduced from the supplied material still depends on the model's judgment and needs human review.

## Failure 2: truncated answer from a reasoning model

**Observed:** same paper and model, first attempt. The response ended with `finishReason: MAX_TOKENS` after 96 s.

**Why:** the output limit was 8,000 tokens. Gemini 3.x spends part of that budget on hidden reasoning before writing the JSON dossier, so the answer was cut off.

**What went right:** the validator rejected the incomplete JSON; no partial or invented review was saved. The dossier fell back to the deterministic pre-review and stated why.

**What went wrong too:** the token usage of the rejected call was lost, so its cost could not be measured.

**Fix:** output limit raised to 32,000 tokens; usage is now recorded even for truncated answers (`TruncatedResponse` in `review.py`); regression test `tests/test_providers.py::test_truncated_gemini_rejected_with_metering_kept`.

## Failure 3: all-or-nothing validation discarded every review

**Observed:** first full-collection run with `gemini-3.8-flash` (5 papers, 415 s, ~167k input / ~40k output tokens). All five reviews were rejected: four because the model omitted the technical field `schema_version: 2` while returning otherwise well-formed v2 content, and one (Parsons) because a single quote did not appear verbatim in its cited source.

**Why:** the validator rejected the whole review on the first invalid element. That was safe (nothing invented reached a dossier) but useless: valid, correctly cited findings were thrown away with the one bad quote, and the output fell back to an inventory with no verdicts.

**Fix:** item-level validation (`salvage=True` in `validate_review`). An invalid claim, gap, question, citation context or recommendation citation is dropped and recorded in the dossier limitations (`validation_dropped`); valid items are kept; a review with no valid claim is still rejected. Quotes are matched verbatim except for whitespace, because PDF extraction inserts line breaks; words, digits and punctuation must still match exactly. A missing version flag is tolerated because the system itself requested v2, but every v2 field stays mandatory. Tests: `tests/test_salvage.py`.

## Failure 4: "reproductions" that only copied a cell, and a loose tolerance that hid a discrepancy

**Observed (8 Dec 2026, reproduction agent, real runs):**

- On Meigs, the model "reproduced" *41 cases* by reading the cell `41` from a CSV that is itself a transcription of the paper's figure, then compared 41 with 41. Eighteen such checks all "passed" and added no evidence.
- On Mathys, the model recomputed the share of down-regulated genes in inhibitory neurons as **94.44%** and accepted it as matching the paper's **95%**, writing "94.4% → 95%", which is a wrong rounding.

**Why:** the model both wrote the analysis and decided whether it matched, with a tolerance of its own choosing.

**Fix:** two deterministic checks the model cannot override. (1) `rounding_consistent` rounds the computed value to the precision printed in the paper; if it differs, the check fails. (2) `_copied_cell` marks a result as *transcription consistency, not reproduction* when the "computed" number literally appears as a cell in the data used. The prompt now requires deriving numbers from other quantities. Tests: `tests/test_strictness.py`, `tests/test_transcription.py`.

## Failure 5: scanned 1993 PDF without spaces between words

**Observed:** every quote from Strittmatter (1993) was rejected. Its OCR text layer reads `ApolipoproteinE:High-aviditybindingto…`; the model quoted it correctly with spaces.

**Fix:** if a normal match fails, quotes are compared with all whitespace removed (every letter, digit, punctuation mark and capital must still match in order), and the dossier warns that the page has a defective OCR layer. Test: `test_real_case_ocr_without_spaces`.

## Failure 6: a weaker model used the council to argue for upgrades

**Observed (9 Dec 2026, full run with `gemini-3-flash-preview`, council enabled):** the model ran out of output tokens in 4 of 5 papers (`MAX_TOKENS`, heavy hidden reasoning), and its council raised "major" objections such as *"Cannot be assessed is wrong because the paper explicitly reports the sensitivity"*, proposing **Verified**.

**What held:** the adjudication rule that criticism can never upgrade a verdict blocked every one of these (0 verdict changes). A reported number is not a verification.

**What failed:** those rejected objections were still copied into "documented problems" and "questions for authors", polluting the dossier with arguments the system itself had rejected.

**Fix:** objections that propose a less cautious verdict are kept only in the council log, marked *rejected: criticism cannot raise a verdict*, and never copied into the dossier; the council prompt now states that reported text never makes a claim Verified. Test: `test_real_case_upgrade_attempt_not_copied_into_dossier`. Model choice matters: we keep `gemini-3.8-flash` for review and `gemini-3.6-flash` for the council, both measured on this collection.

## Failure 7: our own system overstated its evidence, and the critical council caught it

**Observed (9 Dec 2026):** when the council (`gemini-3.6-flash`) was applied to the final `gemini-3.8-flash` review of Meigs, its statistics member objected that claim C3 was labelled *Verified (reproduced)* although the percentages were recomputed by dividing **grouped counts from a 3-row CSV transcribed from the paper's figure**.

**The council was right.** EvidenceLab labelled a check "independent reproduction" whenever the code used more than one row. Recomputing 24.9% from 605/2434 checks arithmetic consistency with a summary table; it does not reproduce the study's analysis. Our rule turned arithmetic into reproduction, which overstated the evidence. That is exactly the error the challenge's "judgment under uncertainty" criterion penalises.

**Fix:** independent reproduction now requires sample-level data (at least 30 data rows in the file and in the computation); smaller tables are summary tables and their checks are *arithmetic*. `rescope_dossier` re-applies the rule to existing outputs, and `python -m evidencelab.rerender` re-runs every deterministic rule without any API call. Result on Meigs: all 5 checks became arithmetic, the council's stored objection then downgraded C3 to *Cannot be assessed*, and C1/C2 stayed *Verified* with the honest scope "arithmetic". Mathys keeps its 4 independent reproductions (tables with thousands of gene rows). Tests: `test_real_case_summary_table_is_arithmetic_not_reproduction`, `test_rescope_existing_dossier_without_api`.

## Known structural limitation: an authentic quote can support a wrong claim

The validator checks that every cited source ID exists and every quote appears verbatim in that source. It does **not** check that the quote logically supports the claim. A claim stating "999 participants" with an authentic quote saying "100 participants" passes mechanical validation. This is reproduced in `tests/test_review.py::test_semantic_limitation_is_explicit`. For that reason, model reviews are labelled `model_review_unconfirmed` and need human confirmation.
