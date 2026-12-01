# Reconciliation Record (A09) — Spec vs. Implementation

> **Variant note.** This record reconciles the specifications (A01–A07) against the
> implementation as it stands **at the time of writing** — before any code change. Its
> purpose is to make the distinction between "we fixed the code" and "we decided the spec
> was wrong" auditable. It is written now, before the fixes, so the pre-reconciliation
> state is on the record; the fixes are recorded as *resolutions* against this baseline.

| Metadata Field | Value |
| :--- | :--- |
| **Document ID** | `FM-REC-001` |
| **Version** | `1.0.0-pre-reconciliation` |
| **Author / Owner** | *(populated at execution run)* |
| **Project Scope** | IFRS 9 ECL Methodology Demonstration (Public Data) |
| **Artifact Type** | Reconciliation record — spec-vs-implementation divergences and their resolutions |
| **Baseline** | NB01 / NB02 as run under `20260921_130428` (see audit log) |
| **Cross-Referenced Artifacts** | A01 (PDR), A02 (AS), A03 (Data Spec), A04 (FDL), A05 (MD), A07 (DCR), A08 (Method Spec), A11 (Results) |

> **Governance & Scope Notice.** A divergence is recorded as a divergence, not reclassified
> as a design choice. Where the spec is authoritative, the code is wrong and will be fixed;
> where the spec was wrong, the spec change is recorded here with its rationale. The
> resolution column states which, and why. A row may not be closed by editing the spec to
> match the code unless the spec was demonstrably wrong on its own terms.

---

## 1. Divergence register

Each row records the spec's requirement, the implementation's behavior, and the resolution.
Resolution codes: **CODE** (fix the code to match the spec), **SPEC** (fix the spec, with
rationale), **RECORD** (divergence accepted and disclosed; no fix).

| ID | Artifact | Spec says | Implementation does | Resolution | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| D-01 | A05 §3.1 | PD risk score uses a fixed-domain construction; each term clipped to [0,1]; weights sum to 1.0; no sample-dependent division | NB01 normalizes by sample `max(risk_score)`; terms are not clipped | **CODE** — NB01 changes to the fixed construction (Option A) | Open |
| D-02 | A05 §3.1 | Each feature term clipped to [0,1] before weighting; `t_fico = clip((720−FICO_BOR)/200,0,1)` etc. | NB01 uses un-clipped `(1 − (FICO_BOR−620)/212)` and `(AGE/36)`; `risk_score` is not on [0,1] | **CODE** — NB01 changes to the clipped, forward-scaled terms | Open |
| D-03 | A03 §4.1 / DCR | Investigation threshold 20%; drop threshold 50% (two-tier) | NB01 drops at >50% only; no 20% investigation flag; assumptions register records ">50%" | **SPEC** — A03 revised to the two-tier rule (R-01); NB01 to add the 20% investigation flag | Open |
| D-04 | A03 §1.2 / A01 L11 | Record at load whether `ID` repeats; if it does, the sample is loan-months, not loans | NB01 samples rows; never checks `ID` repetition; portfolio counts treat rows as loans | **CODE** — add `df['ID'].duplicated().sum()` check and record in the audit log and DCR | Open |
| D-05 | A01 L12 / A03 §1.1 | Record what construction `TARGET` reflects (loan-month delinquency vs. loan-level default); downstream counts inherit the caveat | NB01 renames `TARGET` → `default` without a construction check; `delinquency_state = default × 5` labels it "180+ DPD" without justification | **CODE** — add a TARGET-construction check (distribution by `DPD_INT` / delinquency fields) and record what the evidence supports; L12 stays open until the check is recorded | Open |
| D-06 | A03 §2.3 | No synthetic fallback (original wording) | NB01 falls back to synthetic on any exception and on "no CSV found in ZIP" | **SPEC** — A03 revised to permit a *loud, recorded, non-authoritative* fallback (R-06) | Open |
| D-07 | A07 AP-02 | LGD benchmark 40–60% (fail outside 30–70%) | NB01 measured mean `lgd_final = 0.1418` (14.18%), outside the 30–70% failure band | **RECORD** — AP-02 FAILED for this run; the register's worked example is now this run's actual result. No threshold change. | Open (disclosure) |
| D-08 | A04 §1.3 `KNOWN_LEAKAGE` | Post-origination and target-derived fields excluded from the predictor matrix | NB02 excludes `delinquency_state` from correlation analysis with a correct comment; no other `KNOWN_LEAKAGE` check is visible | **CODE** — confirm the full `KNOWN_LEAKAGE` set is excluded in NB02/NB03; current exclusion is compliant for the one column that appears | Partially compliant |
| D-09 | A01 L11 / A11 | Portfolio-level figures are conditional on the unit-of-analysis check | Output reports 100,000-row sample as "100,000 loans" in narrative; the DCR and A11 must qualify | **RECORD** — any portfolio figure citing this run is qualified pending D-04 | Open |

---

## 2. Reconciliation sequence

The resolutions are ordered so that each step is checkable against the baseline above:

1. **Spec fixes first (already made).** A03 §4.1 two-tier rule (D-03) and A03 §2.3 fallback
   rule (D-06) were revised before any code change, so the spec and the code no longer
   conflict in opposite directions. A05 §3.1's Option A note (D-01) was added for the same
   reason.
2. **Code fixes (Option A).** NB01 is changed to the fixed-domain PD construction (D-01,
   D-02). The change is verified by recomputing `pd_estimate` on the same sample and
   confirming it is a function of the loan's features only — e.g. recompute on a 10,000-row
   subsample and a 100,000-row sample and confirm a given loan receives the same PD in both.
3. **Add the two missing checks.** NB01 gains the `ID`-repetition check (D-04) and the
   TARGET-construction check (D-05). Both are *additions*, not fixes — they close L11 and
   L12 or record why they cannot close.
4. **Re-run.** NB02–NB06 re-run on the reconciled clean frame. The DCR §4 results are
   re-recorded under a new run ID, and the A11 results are updated.
5. **Close or re-open.** Each row above is marked Closed (with the new run ID) or re-opened
   with the reason. AP-02 (D-07) remains a disclosed failure unless a version bump and
   rationale change the threshold — which the anti-gaming rule forbids doing to make the run
   pass.

---

## 3. What this record does not do

- It does not decide whether the project is fit for purpose. That is A03 §9.3 and A07 §6.
- It does not re-open the anti-gaming provision. AP-02 firing is the provision working; D-07
  is recorded as a failure, not as a threshold error.
- It does not resolve L11 and L12 by assertion. D-04 and D-05 add the checks; the *outcome*
  of those checks is what closes them, and if the outcome is "the construction is
  unverifiable," they stay open with that recorded.
- It does not change A01, A04, or A07. Those artifacts were right; the divergences are
  recorded against them, not edited into them.

---

## 4. Document control

| Field | Value |
| :--- | :--- |
| **Document ID** | `FM-REC-001` |
| **Version** | `1.0.0-pre-reconciliation` |
| **Status** | Open — all rows open pending code changes and re-run; spec fixes (D-03, D-06, D-01 note) complete |
| **Owner** | *(populated at execution run)* |
| **Related documents** | A01, A02, A03, A04, A05, A07, A08, A11 |
| **Next review** | Upon completion of the code fixes and re-run, or next DCR MAJOR bump |
