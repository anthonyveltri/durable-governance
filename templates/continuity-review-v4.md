# Continuity Review Checklist (Version 4)

**Developed by Anthony Veltri** ([anthonyveltri.com](https://anthonyveltri.com/) · [ORCID 0009-0009-8697-6103](https://orcid.org/0009-0009-8697-6103))

- **Edition:** Version 4 (machine schema alias: `4.0`)
- **Canonical URL:** https://anthonyveltri.com/continuity-review-checklist/
- **Documentation & JSON Schema:** https://anthonyveltri.github.io/durable-governance/continuity-review/ (`continuity-review-v4.schema.json`)
- **Zenodo Version DOI:** https://doi.org/10.5281/zenodo.24571958 (Concept DOI: https://doi.org/10.5281/zenodo.24571957)
- **License:** CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- **Adaptation credit:** *"Adapted from Continuity Review Checklist (Version 4) by Anthony Veltri, https://doi.org/10.5281/zenodo.24571958, licensed under CC BY 4.0. Changes include: [describe modifications]."*

For long-term scientific or operational infrastructure facing a reorganization, closure, transfer, staffing change, or vendor offboarding. Use it before the decision, while loss is still recoverable. A first-pass two-person worksheet (30-minute target): reference supporting records rather than reproducing them.

---

## Review Header

| Field | Entry |
| :--- | :--- |
| **Capability under review** | |
| **Pending action** | |
| **Reviewer (domain lead + decision authority)** | |
| **Action date (YYYY-MM-DD)** | |

---

## 1. What must continue
*Name the capability, not the building.*

| Prompt | Entry |
| :--- | :--- |
| **The scientific or operational capability, in one sentence** | |
| **Who relies on it, and what depends on it** | |
| **Consulted / not yet consulted (users, partners, outside data users)** | |

---

## 2. Where exposure sits
*Verified means the continuity requirement is supported by evidence you can reference. A known gap stays unresolved until mitigated or accepted.*

| Layer and question | Verified | Unresolved | N/A | Evidence reference (required if Verified) |
| :--- | :---: | :---: | :---: | :--- |
| **Translation:** do decision makers see the consequences, dependencies, and options? | [ ] | [ ] | [ ] | |
| **External protection:** what enforceable obligations or review requirements apply? | [ ] | [ ] | [ ] | |
| **Internal governance:** who decides, and who must evaluate continuity first? | [ ] | [ ] | [ ] | |
| **Custody:** who holds the record, and who holds the context to interpret it? | [ ] | [ ] | [ ] | |
| **Operations:** who runs it day to day, with what staff and funding, and who is the backup? | [ ] | [ ] | [ ] | |

---

## 3. Dependencies
*A missing fallback is a vulnerability. Ask whether the action removes or weakens it.*

| Dependency | Current holder | Action weakens it? | Fallback if lost |
| :--- | :--- | :--- | :--- |
| **People** | | | |
| **Facilities and equipment** | | | |
| **Agreements and permits** | | | |
| **Funding** | | | |
| **Interpretive context (documented and tacit)** | | | |

---

## 4. Record and context
*An archive or platform can preserve the record while the knowledge needed to interpret it is lost. If an item genuinely does not apply (for example, physical samples in a pure software handoff), record `not_applicable: true` with a specific `inapplicable_reason`.*

| Item | Planned | Verified | Supporting record / readback log (or `inapplicable_reason` if N/A) |
| :--- | :---: | :---: | :--- |
| **Data and samples are stored where they will survive the action, with storage conditions maintained** | [ ] | [ ] | |
| **Method changes, calibration history, compromised batches, and site history are documented** | [ ] | [ ] | |
| **A successor has demonstrated correct interpretation of selected records, not only met the holder** | [ ] | [ ] | |

---

## 5. Last recoverable decision point

| Readiness deadline: when must transfer be complete (e.g., a key departure)? | Irreversible exposure: after what event can the capability no longer be restored? Would a gap break a continuous record? | Accountable through completed transfer or authorized termination; acknowledged on: |
| :--- | :--- | :--- |
| | | |

*Optional companion field (schema extension accounting for mitigation lead time):* **Latest mitigation authorization date (YYYY-MM-DD):** `________________`

---

## 6. Decision gate
*An authorized role decides against the evidence. Choose one recorded exit, or record an open/escalated review while withholding a readiness finding (`readiness_finding_withheld: true` while pending; `false` once an exit is recorded, with `mitigate` issuing a formal conditional-hold finding where `transfer_hold_until_verified: true` and `transfer_clearance_claimed: false`).*

| Gate exit | Required condition and record |
| :--- | :--- |
| **[ ] Demonstrate** | Continuity is in place. Evidence reference: |
| **[ ] Mitigate** | Action and owner; transfer waits until verified complete on: |
| **[ ] Accept defined loss** | Capability given up, stated plainly, and obligations checked: |
| *(Open / Escalated)* | *[ ] Gate pending or escalated unresolved (readiness finding withheld; transfer clearance not claimed)* |

| Decision footer field | Entry |
| :--- | :--- |
| **Specification or acceptance criteria reference** | |
| **Approving role and date** | |
| **Escalation route if unresolved** | |
| **Revisit when (date or triggering event)** | |

**Boundary reminders:**
- Not an exit: acting with no recorded answer. Accepting a loss never makes an otherwise impermissible action acceptable.
- Completing this checklist is not protection. It records a position that holds only while its conditions are maintained. Revisit it on the date or event above, and whenever a new decision touches the capability.
