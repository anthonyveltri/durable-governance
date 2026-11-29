# Durable Governance

**Developed by Anthony Veltri** ([anthonyveltri.com](https://anthonyveltri.com/) · [ORCID 0009-0009-8697-6103](https://orcid.org/0009-0009-8697-6103) · [GitHub](https://github.com/anthonyveltri))

A requirement can be met while the outcome it was meant to protect remains exposed. If two ways of delivering a commitment satisfy the same written requirement, what does each one actually make possible for the people who rely on it? Durable Governance helps you compare those choices, identify what would demonstrate delivery, and decide what to make explicit before circumstances change.

Tools for testing what a commitment delivers in practice and whether it will hold through change. Includes portable worksheets, worked public-record and enterprise AI cases, a baseline delivery comparison fixture, Draft 2020-12 JSON Schemas, and an executable conformance suite.

Three methodological contributions anchor the instruments in this repository:

1. **Route-by-route commitment testing:** Assessing institutional and vendor commitments across each material route to loss rather than treating a headline promise or contract banner as a single score.
2. **Pre-loss timing verification:** Testing whether an enforcement mechanism or procedural gate can deter or stop a specific action before the resulting loss becomes irreversible.
3. **Demonstrated handoff (operational readback):** Requiring a successor to demonstrate correct interpretation of selected records rather than merely attending a handoff meeting or signing an inventory sheet.

Documentation site: **[anthonyveltri.github.io/durable-governance/](https://anthonyveltri.github.io/durable-governance/)**

---

## Sequence Your Review: Delivery First, Then Durability, Then Continuity

Each worksheet fits inside an existing procurement review, change approval, or handoff meeting without new software or an extra committee, adding JSON Schemas only when teams want consistent validation across tools or over time. Evidence across this repository spans four distinct tiers: the dated public-record Bartlett snapshot (`2026-11-26`), synthetic and composite decision fixtures, first-party operational use gating AI maintenance on *The Practitioner Archive*, and executable conformance tests (which verify rule consistency, not field-trial efficacy).

1. **Comparing ways to fulfill a written requirement:** Before debating enforcement, identify the outcome people rely on and compare what competing ways of fulfilling the same written requirement actually make possible, what observable check distinguishes them, and what remains unknown (`evidence_limit`). Inspect **[Compare Delivery Before Assessing Durability](https://anthonyveltri.github.io/durable-governance/commitment-durability/#compare-delivery)** and the validated companion fixture ([`examples/required-baseline-delivery-comparison.json`](examples/required-baseline-delivery-comparison.json)).
2. **Reviewing a vendor contract, AI pledge, or public assurance:** Before relying on a vendor contract, AI data-handling pledge, or institutional assurance, check each material route to loss, who can amend or waive the restriction, which exceptions or liability caps apply, and whether anyone can intervene before irreversible harm occurs. Run the **[Commitment Durability Assessment](https://anthonyveltri.github.io/durable-governance/commitment-durability/)** ([Markdown worksheet](templates/commitment-durability-v1.md), [CSV worksheet](templates/commitment-durability-v1.csv), [JSON Schema](schemas/commitment-durability-v1.schema.json), [interactive diagnostic](https://anthonyveltri.com/commitment-durability-diagnostic/), and [Doctrine 18 Companion living source](https://anthonyveltri.com/guide/doctrine-18-companion-the-five-levels-of-commitment-durability/)).
3. **Approving a reorganization, facility/system move, or handoff:** Verify that the operational or scientific capability and the tacit context needed to run it can survive the change. Run the **[Continuity Review Checklist](https://anthonyveltri.github.io/durable-governance/continuity-review/)** (first-pass two-person gate; 30-minute target; [Markdown worksheet](templates/continuity-review-v4.md), [CSV worksheet](templates/continuity-review-v4.csv), [JSON Schema](schemas/continuity-review-v4.schema.json), and [canonical overview on anthonyveltri.com](https://anthonyveltri.com/continuity-review-checklist/)).

Additional guides in this repository:

- **[Examples of Operational Evidence for Selected ISO/IEC 42001:2023 Requirements and Controls](https://anthonyveltri.github.io/durable-governance/iso-42001-alignment/):** Informative crosswalk showing where completed Continuity Reviews, Commitment Durability route profiles, and Practitioner Claim Records can supply concrete decision records alongside an organization's AI Management System (AIMS) processes.
- **[Evidentiary Architecture and Practitioner Archive Blueprint](https://anthonyveltri.github.io/durable-governance/blueprint/):** Reference architecture documenting bounded claims ([`practitioner-claim-v1.schema.json`](schemas/practitioner-claim-v1.schema.json)), portable configuration for baseline delivery comparisons, and first-party readback gates for AI agents. These guides are written in software-agnostic terms on purpose so teams can map the schemas and verification steps onto platforms they already run rather than replacing working tools, or reach out via the [Introductions page](https://anthonyveltri.com/introductions/) when a turnkey replication of the live reference stack is needed ([read the full note](https://anthonyveltri.github.io/durable-governance/blueprint/#software-agnostic)).
- **[Companion Field Note: Dimensional Lumber for the Next Guy (Why I Put Plain-Language Checklists Into JSON)](https://anthonyveltri.com/durable-governance/):** Plain-language narrative on `anthonyveltri.com` explaining when pre-milled checklists and JSON Schemas earn their keep, how urgency shortens structure onto the handoff, and how `CLM-2026-021` ([`examples/practitioner-claim-assurance-qualifiers-v1.json`](examples/practitioner-claim-assurance-qualifiers-v1.json)) encodes those boundaries.

---

## Quickstart: Run the Conformance Suite in 10 Seconds

Requires Python 3.10 or newer. Install the pinned JSON Schema validator (including active `date` and `uri` format checkers) in a local virtual environment and run the full conformance suite:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/validate_conformance.py
```

### What Schema Validation Enforces: Rejecting Unverified Claims of Protection

In the Continuity Review Checklist, marking an exposure layer `"verified"` without citing a specific non-placeholder `evidence_reference` is a schema error, not a formatting warning. Inspect the complete 6-section payload below (modeled on [`examples/continuity-review-field-station-v4.json`](examples/continuity-review-field-station-v4.json), with **only** `exposure_layers.custody` set to `{"status": "verified", "evidence_reference": ""}`) to see the gate isolate that exact failure:

```json
{
  "schema_id": "https://anthonyveltri.github.io/durable-governance/schemas/continuity-review-v4.schema.json",
  "instrument_edition": "4.0",
  "evidence_context": "hypothetical_worked_case",
  "header": {
    "capability_under_review": "40-year watershed soil and water sample archive and analytical context",
    "pending_action": "Close field station laboratory and relocate physical sample archive to regional repository",
    "reviewer": "Field Station Lead Scientist and Regional Research Program Officer",
    "action_date": "2027-09-01"
  },
  "what_must_continue": {
    "capability_one_sentence": "Preserve retrievable physical watershed samples alongside the calibration, batch-compromise, and method-change history required for valid multi-decade chemical reanalysis.",
    "who_relies_and_what_depends": "Station hydrologists, three external university biogeochemistry groups, and regional water-quality baseline assessments.",
    "consulted_status": "Internal station staff and receiving repository director consulted; external university investigators not yet consulted."
  },
  "exposure_layers": {
    "translation": { "status": "unresolved" },
    "external_protection": {
      "status": "verified",
      "evidence_reference": "Cooperative Watershed Research Agreement Section 6.2 (2022-2029)."
    },
    "internal_governance": { "status": "unresolved" },
    "custody": { "status": "verified", "evidence_reference": "" },
    "operations": { "status": "unresolved" }
  },
  "dependencies": {
    "people": {
      "current_holder": "Senior laboratory technician (retiring 2027-07-31)",
      "action_weakens_it": "Yes; laboratory closure eliminates the technician billet.",
      "fallback_if_lost": "No trained backup able to reconcile legacy sample codes."
    },
    "facilities_and_equipment": {
      "current_holder": "Field station climate-controlled archive room",
      "action_weakens_it": "Yes; decommissions station storage.",
      "fallback_if_lost": "Regional repository Vault B once shelf allocation is confirmed."
    },
    "agreements_and_permits": {
      "current_holder": "Station administration under Cooperative Watershed Research Agreement",
      "action_weakens_it": "Yes; draft custody memo covers physical crate storage only.",
      "fallback_if_lost": "Amend inter-unit custody memorandum before shipment."
    },
    "funding": {
      "current_holder": "Field station operating line item",
      "action_weakens_it": "Yes; operating funds terminate at closure.",
      "fallback_if_lost": "Regional repository curation budget must absorb retrieval labor."
    },
    "interpretive_context": {
      "current_holder": "Paper sample logs and tacit batch-anomaly knowledge",
      "action_weakens_it": "Yes; shipping boxes without readback severs pre-2008 usability.",
      "fallback_if_lost": "None once technician departs without verified successor readback."
    }
  },
  "record_and_context": {
    "data_and_samples_survival": { "planned": true, "verified": false },
    "method_and_calibration_history_documented": { "planned": true, "verified": false },
    "successor_demonstrated_interpretation": { "planned": true, "verified": false }
  },
  "last_recoverable_decision_point": {
    "readiness_deadline": "2027-07-15 (two weeks prior to technician retirement)",
    "readiness_deadline_date": "2027-07-15",
    "irreversible_exposure": "Crate shipment or technician departure without reconciled logs and successor readback.",
    "accountable_role_through_transfer": "Regional Repository Curator",
    "acknowledged_on": "2026-11-28",
    "latest_mitigation_authorization_date": "2027-02-01"
  },
  "decision_gate": {
    "decision_status": "recorded",
    "selected_exit": "mitigate",
    "escalation_triggered": false,
    "readiness_finding_withheld": false,
    "transfer_clearance_claimed": false,
    "mitigation_action": "Hold shipment until Section 6.2 notice check, custody memo amendment, inventory reconciliation, and blinded readback complete.",
    "mitigation_owner": "Regional Repository Curator and Field Station Lead Scientist",
    "verified_complete_target_date": "2027-07-15",
    "transfer_hold_until_verified": true,
    "specification_or_acceptance_criteria_reference": "Archive Transfer Acceptance Protocol FS-ARC-2027-04",
    "approving_role_and_date": {
      "approving_role": "Regional Research Director",
      "approval_date": "2026-11-28"
    },
    "escalation_route_if_unresolved": "Associate Deputy Director for Research Operations",
    "revisit_when": "2027-05-15 midpoint check or 2027-07-15 verification gate"
  }
}
```

Run the schema check directly against the matching negative test fixture in `tests/continuity-review-test-cases-v4.json`:

```bash
.venv/bin/python scripts/validate_conformance.py --explain-case cr4-fail-verified-missing-evidence
```

### What Automated Checks Establish vs. What Requires Human Judgment

- **Structural and non-placeholder validation (JSON Schema Draft 2020-12 & companion fixture rules):** Enforces populated, non-placeholder fields (`unknown`, `none`, `n/a`, `tbd`, `not reviewed`, and whitespace/case variants are rejected on verified evidence fields), allowed status tokens, valid ISO 8601 dates and URIs, mutually exclusive `decision_gate` flags, cross-section clearance checks (`demonstrate` or `transfer_clearance_claimed: true` requires zero `unresolved` exposure layers, every Section 4 item either `verified: true` or explicitly `not_applicable: true` with a non-placeholder `inapplicable_reason`, and at least one Section 4 item `verified: true`), non-empty `delivery_check` and `evidence_limit` plus `statement_basis` tags on baseline delivery comparisons, and the 6 required core fields (`claim_statement`, `direct_experience`, `evidence_items`, `breaks_when`, `uncertainty`, and `prohibited_claims`, alongside 20 optional context fields) on Practitioner Claim Records.
- **Executable consistency checks (`scripts/validate_conformance.py`):** Verifies that the reported or withheld Commitment Durability summary follows normatively from the supplied route ratings and materiality flags (testing weakest material route, `Level 5A` and `Level 5B` summary equivalence at `Level 5`, the `Unprotected` floor over `Unscored` routes, and mandatory summary withholding when an `Unscored` or `unresolved_materiality` route could lower a `Level 1` to `Level 5` result). Also enforces cross-field ISO 8601 date ordering on Continuity Reviews, RFC 4180 rectangular header/column integrity on CSV templates, local HTML links and fragment targets, JSON-LD `sameAs` parity and path-scoped licensing metadata, and typography hygiene.
- **Reviewer judgment (cannot be automated):** Schema and consistency checks verify structural completeness and normative aggregation, while human reviewers verify substantive adequacy. Specifically, the 12 normative Commitment Durability cases also illustrate substantive coverage, timing, and materiality judgments that code cannot derive from raw text alone: whether a delivery variant genuinely protects the relying party's intended outcome, whether a cited clause covers the named operational dependency or permits the loss by default, whether a liability cap is material to a specific vendor, whether enforcement can act inside the real operational window, and whether a successor's readback genuinely interpreted a complex record rather than repeating text verbatim.

---

## Which Version Should I Cite?

Repository releases (`0.1.0`) version the combined code, schemas, companion fixtures, and documentation bundle (see [`CITATION.cff`](CITATION.cff) and [`release-manifest.json`](release-manifest.json)). To reproduce and cite the exact Release `0.1.0` bundle (especially for pre-Zenodo `1.0 Draft` artifacts), use the `v0.1.0` tag permalink (`https://github.com/anthonyveltri/durable-governance/tree/v0.1.0`; GitHub Release `v0.1.0` also records the full 40-character commit SHA permalink):

> `Veltri, A. (2026). durable-governance: Decision Gates for Commitment Delivery, Durability, and Operational Continuity (Release 0.1.0, tag v0.1.0). https://github.com/anthonyveltri/durable-governance/tree/v0.1.0`

**Schema `$id` URI maintenance:** I intend to keep this `1.0 Draft` schema available at its published URL (`https://anthonyveltri.github.io/durable-governance/schemas/commitment-durability-v1.schema.json`). If the post-Zenodo final edition changes `instrument_edition`, it will either widen the allowed enum backward-compatibly or publish at a new edition-specific schema URI rather than breaking existing `1.0 Draft` records.

When citing an assessment method or worksheet in a report, contract review, or academic paper, cite the specific instrument edition below:

| Instrument | Public Edition | Schema `$id` | DOI / Citation Anchor |
| :--- | :--- | :--- | :--- |
| **Continuity Review Checklist** | `Version 4` (machine alias `4.0`) | [`continuity-review-v4.schema.json`](https://anthonyveltri.github.io/durable-governance/schemas/continuity-review-v4.schema.json) | Version DOI: [10.5281/zenodo.24571958](https://doi.org/10.5281/zenodo.24571958)<br>Concept DOI: [10.5281/zenodo.24571957](https://doi.org/10.5281/zenodo.24571957)<br>Canonical page: [anthonyveltri.com/continuity-review-checklist/](https://anthonyveltri.com/continuity-review-checklist/) |
| **Commitment Durability Assessment: Specification** | `1.0 Draft` (derived from internal review draft `1.02`) | [`commitment-durability-v1.schema.json`](https://anthonyveltri.github.io/durable-governance/schemas/commitment-durability-v1.schema.json) | Pre-deposit public preview (Zenodo v1.0 deposit pending; cite with [`v0.1.0` tag permalink](https://github.com/anthonyveltri/durable-governance/tree/v0.1.0)).<br>Spec preview: [anthonyveltri.github.io/durable-governance/commitment-durability/](https://anthonyveltri.github.io/durable-governance/commitment-durability/)<br>Diagnostic: [anthonyveltri.com/commitment-durability-diagnostic/](https://anthonyveltri.com/commitment-durability-diagnostic/)<br>Living source: [Doctrine 18 Companion](https://anthonyveltri.com/guide/doctrine-18-companion-the-five-levels-of-commitment-durability/) |
| **Practitioner Claim Record** | `1.0` | [`practitioner-claim-v1.schema.json`](https://anthonyveltri.github.io/durable-governance/schemas/practitioner-claim-v1.schema.json) | Blueprint reference: [anthonyveltri.github.io/durable-governance/blueprint/#practitioner-claim-record](https://anthonyveltri.github.io/durable-governance/blueprint/#practitioner-claim-record) |

---

## Repository Structure

```text
durable-governance/
├── CITATION.cff                                       # Repository citation metadata (CFF 1.2.0)
├── LICENSE                                            # Dual-license scope, third-party notice, and adaptation credit lines
├── LICENSE-CC-BY-4.0.txt                              # CC BY 4.0 legal code (specs, schemas, templates, examples, docs)
├── LICENSE-MIT.txt                                    # MIT license (scripts/)
├── release-manifest.json                              # Machine-readable map of instrument editions, schemas, fixtures, and DOIs
├── requirements-dev.txt                               # Pinned validator dependency (jsonschema[format-nongpl]==4.23.0)
├── schemas/
│   ├── continuity-review-v4.schema.json               # Draft 2020-12 schema mirroring Continuity Review Checklist v4
│   ├── commitment-durability-v1.schema.json           # Draft 2020-12 schema for Commitment Durability Assessment 1.0 Draft
│   └── practitioner-claim-v1.schema.json              # Draft 2020-12 schema for bounded Practitioner Claim Records
├── templates/
│   ├── continuity-review-v4.md                        # Printable / portable Markdown worksheet with attribution header
│   ├── continuity-review-v4.csv                       # Strict 10-column RFC 4180 spreadsheet / ticketing import template
│   ├── commitment-durability-v1.md                    # Seven-column Commitment Durability worksheet in Markdown
│   └── commitment-durability-v1.csv                   # Strict 11-column RFC 4180 Commitment Durability spreadsheet template
├── examples/
│   ├── required-baseline-delivery-comparison.json     # Companion fixture comparing delivery variants under one baseline plan
│   ├── continuity-review-field-station-v4.json        # Worked field-station archive transfer case (Mitigate gate with hold)
│   ├── bartlett-experimental-forest-v1.json           # Dated public-record assessment (2026-11-26) of Bartlett Experimental Forest
│   ├── enterprise-ai-service-agreement-v1.json         # Seven-route composite Enterprise AI production-use assessment
│   ├── practitioner-claim-assurance-qualifiers-v1.json # Worked Claim Record (CLM-2026-021) on headline assurances vs. qualifiers
│   └── practitioner-claim-readback-gate-v1.json        # Worked Practitioner Claim Record on operational readback at handoffs
├── tests/
│   ├── continuity-review-test-cases-v4.json           # Positive and negative gate, clearance, date, and placeholder cases
│   ├── normative-test-cases-v1.json                   # All 12 normative Commitment Durability cases + companion delivery tests
│   └── practitioner-claim-test-cases-v1.json          # 1 minimal 6-field positive + 6 required-omission & guardrail negative cases
├── scripts/
│   └── validate_conformance.py                        # Schema, CSV, companion, date-order, derived-summary, HTML, and hygiene validator
└── site/                                              # Clean static HTML5 documentation site for GitHub Pages
    ├── .nojekyll
    ├── llms.txt
    ├── index.html
    ├── assets/style.css
    ├── continuity-review/index.html
    ├── commitment-durability/index.html
    ├── iso-42001-alignment/index.html
    └── blueprint/index.html
```

---

## Licensing and Portable Attribution

- **Specifications, JSON Schemas, worksheets, worked cases, companion fixtures, and documentation:** Licensed under **[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)** (`LICENSE-CC-BY-4.0.txt`).
- **Validation scripts (`scripts/`):** Licensed under the **MIT License** (`LICENSE-MIT.txt`).
- **Adaptation credit template:** When adapting a worksheet or schema for internal governance, procurement, or client delivery, keep attribution visible in the adapted document:
  > `"Adapted from Continuity Review Checklist (Version 4) by Anthony Veltri, https://doi.org/10.5281/zenodo.24571958, licensed under CC BY 4.0. Changes include: [describe modifications]."`
- **Schema `$id` interoperability recommendation:** Alongside CC BY 4.0's modification-notice and non-endorsement conditions, if you publish a modified JSON Schema that alters validation rules, we recommend assigning a distinct `$id` URI in a domain you control so JSON Schema resolvers do not confuse adapted rules with the canonical schema.

---

## Pilot Invitation: Discuss a Pilot or Implementation

I can lead a scoped pilot with your team. We will choose one pending decision, agree what evidence would change it, and run the review together. You leave with a completed decision record naming the owner for each open exposure, the specific evidence to obtain, the readiness deadline, and the explicit condition for proceeding or holding.

- **Warm introductions (preferred):** [anthonyveltri.com/introductions/](https://anthonyveltri.com/introductions/)
- **Direct project or evaluation inquiries:** [anthonyveltri.com/contact/](https://anthonyveltri.com/contact/)
- **Evaluator and editor orientation:** [anthonyveltri.com/evaluators/](https://anthonyveltri.com/evaluators/)

*Note on responsibility boundaries:* Anthony Veltri developed these instruments and can facilitate or review their application, while the adopting organization retains sole authority for operational decisions, legal interpretation, and risk acceptance.
