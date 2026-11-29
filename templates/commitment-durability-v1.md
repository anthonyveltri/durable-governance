# Commitment Durability Assessment Worksheet (1.0 Draft)

**Developed by Anthony Veltri** ([anthonyveltri.com](https://anthonyveltri.com/) · [ORCID 0009-0009-8697-6103](https://orcid.org/0009-0009-8697-6103))

- **Edition:** `1.0 Draft` (public preview derived from internal review draft `1.02`; Zenodo v1.0 deposit pending)
- **Specification Preview & JSON Schema:** https://anthonyveltri.github.io/durable-governance/commitment-durability/ (`commitment-durability-v1.schema.json`)
- **Interactive Diagnostic:** https://anthonyveltri.com/commitment-durability-diagnostic/
- **Living Explanatory Source:** https://anthonyveltri.com/guide/doctrine-18-companion-the-five-levels-of-commitment-durability/
- **License:** CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- **Adaptation credit:** *"Adapted from Commitment Durability Assessment: Specification (1.0 Draft) by Anthony Veltri, https://anthonyveltri.github.io/durable-governance/commitment-durability/, licensed under CC BY 4.0. Changes include: [describe modifications]."*

Rates how hard it is for an actor to abandon or disable a capability it has promised to protect, route by route, on a stated date. Execution is recorded alongside the rating, never folded into it.

---

## Step 1. Assessment Scope and Capability Definition

| Field | Entry |
| :--- | :--- |
| **Assessment date (YYYY-MM-DD)** | |
| **Assessment period (start to end date)** | |
| **Reason for assessment period** | |
| **Actor (agency, vendor, AI provider, board, or operator)** | |
| **Headline commitment being tested (if applicable)** | |
| **Capability protected (operational terms: staff, data, equipment, funding, access)** | |
| **Material impairment threshold** | |
| **Critical interdependencies** | |
| **Affected stewardship layers** *(operational capacity, custodial integrity, internal governance design, external governance protection, translational accountability)* | |

---

## Step 2 to Step 5. Seven-Column Route Profile

*Allowed Rating tokens:* `Unprotected`, `Unscored`, `Level 1`, `Level 2`, `Level 3`, `Level 4`, `Level 5A`, `Level 5B`. (`Pending` is never a rating token.)
*Allowed Execution statuses:* `Verified`, `Unverified`, `Failed`, or `Not applicable` (with reason; never use `Not applicable` to mask an active `Level 3` or `Level 4` operational/procedural obligation).

| 1. Route to loss | 2. Protection in effect | 3. Rating | 4. Who can reverse it; who can enforce it | 5. Time to irreversible loss vs. time to restrain | 6. Execution (Verified, Unverified, or Failed; steward, evidence, readiness deadline) | 7. Expiry or next decision |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| | | | | | | |
| | | | | | | |
| | | | | | | |
| | | | | | | |

### Evidence Basis and Buyer/Evaluator Verification Log (Companion Table)

| Route to loss | Materiality (`material` / `unresolved_materiality`) | Evidence basis (`public_record_instrument`, `judicial_order`, `public_commercial_terms_pattern`, `api_retention_documentation_pattern`, `stipulated_agreement_fact`) | Source URL & date or fixture anchor | Open question to resolve & responsible owner |
| :--- | :--- | :--- | :--- | :--- |
| | | | | |
| | | | | |

---

## Plausible Excluded Routes

| Excluded route to loss | Basis for exclusion (why non-material or outside assessment period) |
| :--- | :--- |
| | |

---

## Pending Proposals and Enacted Instruments Not Yet in Force (Zero Current Weight)

| Instrument | Category (`pending_proposal` or `enacted_future_effective_date`) | Current stage or future effective date | Current weight | Re-score on commencement? |
| :--- | :--- | :--- | :---: | :---: |
| | | | `0` | Yes / No |

---

## Derived Summary (Never Reported Without the Route Profile Above)

*Rank order (lowest first):* `Unprotected` < `Level 1` < `Level 2` < `Level 3` < `Level 4` < `Level 5` (`Level 5A` and `Level 5B` rank equally and summarize as `Level 5`).
*Summary rules:* Weakest rating across material routes. If any material route is `Unprotected`, report `Unprotected` and keep `Unscored` routes visible. Withhold the summary when no material routes are rated or when an `Unscored` material route (or a route with `unresolved_materiality`) could lower a `Level 1` through `Level 5` summary.

| Field | Entry |
| :--- | :--- |
| **Summary status (`reported` or `withheld`)** | |
| **Overall summary rating (or `null` if withheld)** | |
| **Derivation / withholding reason** | |

---

## Re-score Triggers Applicable to This Profile

| Trigger class | Specific condition or date for this capability |
| :--- | :--- |
| **Principal or sponsor departure** | |
| **Entity or custody transfer** | |
| **Silent upstream drift** | |
| **Closure of external scrutiny** | |
| **Scheduled expiry** | |
| **Clock change** | |
