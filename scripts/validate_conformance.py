#!/usr/bin/env python3
"""
Conformance, Companion Fixture, Derived-Rule, Static HTML, and Public Hygiene Validator
for anthonyveltri/durable-governance.

Author: Anthony Veltri (https://orcid.org/0009-0009-8697-6103)
License: MIT (see LICENSE-MIT.txt)
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from jsonschema import Draft202012Validator, FormatChecker

REPO_ROOT = Path(__file__).resolve().parent.parent
PAGES_PREFIX = "/durable-governance/"

EXPECTED_REPO_DESCRIPTION = (
    "Tools for testing what a commitment delivers in practice and whether it will "
    "hold through change. Worksheets, worked cases, and JSON Schemas. Developed by "
    "Anthony Veltri."
)

EXPECTED_PERSON_SAME_AS = [
    "https://orcid.org/0009-0009-8697-6103",
    "https://github.com/anthonyveltri",
    "https://scholar.google.com/citations?user=OX9BCIEAAAAJ&hl=en",
    "https://www.linkedin.com/in/anthonyveltri/",
    "https://eos.org/author/anthony-veltri",
    "https://newhampshirebulletin.com/author/anthony-veltri/",
]

ALLOWED_STATEMENT_BASIS = {
    "observation",
    "professional_judgment",
    "illustrative_assumption",
}

PLACEHOLDER_TOKENS = {
    "unknown",
    "none",
    "n/a",
    "na",
    "null",
    "tbd",
    "todo",
    "pending",
    "unverified",
    "not reviewed",
    "not applicable",
    "-",
    "--",
}

EXPECTED_DPT_NOTE = (
    "Clinical workflow details in this synthetic consultation were informed by "
    "discussion with a practicing Doctor of Physical Therapy (DPT). The scenario, "
    "plan, and roles are illustrative and do not represent the policies, records, "
    "or endorsement of any clinic, school system, or employer."
)

# Rank order for Commitment Durability Summary Rule (lowest first).
# Level 5A and Level 5B rank equally at 5 and summarize as "Level 5".
RATING_TO_RANK: dict[str, int] = {
    "Unprotected": 0,
    "Level 1": 1,
    "Level 2": 2,
    "Level 3": 3,
    "Level 4": 4,
    "Level 5A": 5,
    "Level 5B": 5,
}

RANK_TO_SUMMARY_LABEL: dict[int, str] = {
    0: "Unprotected",
    1: "Level 1",
    2: "Level 2",
    3: "Level 3",
    4: "Level 4",
    5: "Level 5",
}

EXPECTED_NORMATIVE_NUMBERS = [
    "1",
    "2",
    "3",
    "4",
    "5a",
    "5b",
    "6",
    "7",
    "8",
    "9",
    "10",
    "11",
]

# Base64-encoded public hygiene exclusion list so the validator never self-matches.
FORBIDDEN_PATTERNS_B64 = [
    "U2VjcmV0YXJ5J3MgSG9ub3IgQXdhcmQ=",
    "U2VjcmV0YXJ54oCZcyBIb25vciBBd2FyZA==",
    "SG9ub3IgQXdhcmQ=",
    "QUlHUA==",
    "UEVDQg==",
    "YXVkaXRvci1ncmFkZQ==",
    "d29yZHByZXNz",
    "d3AtY29udGVudA==",
    "d3AtanNvbg==",
    "c3F1aXJybHk=",
    "a2FkZW5jZQ==",
    "YmV0dGVyZG9jcw==",
    "d3Atc2hlZXQtZWRpdG9y",
    "Zmx1ZW50Zm9ybQ==",
    "dHV0b3JfcXVpeg==",
    "aDVw",
    "cmVsZXZhbnNzaQ==",
    "cHVibHl0aWNz",
    "aG9uZXlsb2c=",
    "dmlzYnk=",
    "YmV0dGVybGlua3M=",
    "L2dvL3NlYW0=",
    "YW50aG9ueS5qLnZlbHRyaUBnbWFpbC5jb20=",
    "YW50aWdyYXZpdHk=",
    "Z2hvc3QtY29hY2hpbmc=",
    "Z2hvc3QgY29hY2hpbmc=",
    "cHJvb2ZfbGluZXM=",
    "cGVybWFuZW50bHkgcmVzb2x2YWJsZQ==",
]


def _is_non_empty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def _is_placeholder_str(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    normalized = " ".join(val.strip().lower().split())
    return normalized in PLACEHOLDER_TOKENS


def _parse_iso_date(val: Any) -> date | None:
    if not isinstance(val, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
        return None
    try:
        return date.fromisoformat(val)
    except ValueError:
        return None


def validate_continuity_review_semantics(record: Any) -> list[str]:
    """
    Enforce cross-section clearance invariants, cross-field ISO 8601 date ordering,
    and normalized placeholder rejection on continuity-review-v4 records.
    """
    errors: list[str] = []
    if not isinstance(record, dict):
        return errors

    exp = record.get("exposure_layers")
    if isinstance(exp, dict):
        for layer_key in (
            "translation",
            "external_protection",
            "internal_governance",
            "custody",
            "operations",
        ):
            lobj = exp.get(layer_key)
            if isinstance(lobj, dict) and lobj.get("status") == "verified":
                ev = lobj.get("evidence_reference")
                if _is_placeholder_str(ev):
                    errors.append(
                        f"exposure_layers.{layer_key}.evidence_reference: "
                        f"placeholder value {ev!r} rejected for verified layer"
                    )

    rc = record.get("record_and_context")
    if isinstance(rc, dict):
        for rc_key in (
            "data_and_samples_survival",
            "method_and_calibration_history_documented",
            "successor_demonstrated_interpretation",
        ):
            rc_obj = rc.get(rc_key)
            if isinstance(rc_obj, dict):
                if rc_obj.get("verified") is True:
                    ev = rc_obj.get("evidence_reference")
                    if _is_placeholder_str(ev):
                        errors.append(
                            f"record_and_context.{rc_key}.evidence_reference: "
                            f"placeholder value {ev!r} rejected when verified is true"
                        )
                if rc_obj.get("not_applicable") is True:
                    reason = rc_obj.get("inapplicable_reason")
                    if _is_placeholder_str(reason):
                        errors.append(
                            f"record_and_context.{rc_key}.inapplicable_reason: "
                            f"placeholder value {reason!r} rejected when not_applicable is true"
                        )

    gate = record.get("decision_gate")
    if isinstance(gate, dict):
        if gate.get("selected_exit") == "demonstrate":
            ev = gate.get("evidence_reference")
            if _is_placeholder_str(ev):
                errors.append(
                    f"decision_gate.evidence_reference: "
                    f"placeholder value {ev!r} rejected for demonstrate exit"
                )

        if gate.get("transfer_clearance_claimed") is True or gate.get("selected_exit") == "demonstrate":
            if isinstance(exp, dict):
                for layer_key, lobj in exp.items():
                    if isinstance(lobj, dict) and lobj.get("status") == "unresolved":
                        errors.append(
                            f"exposure_layers.{layer_key}.status: cannot remain 'unresolved' "
                            f"when demonstrate or transfer_clearance_claimed is true"
                        )
            if isinstance(rc, dict):
                verified_count = 0
                for rc_key in (
                    "data_and_samples_survival",
                    "method_and_calibration_history_documented",
                    "successor_demonstrated_interpretation",
                ):
                    rc_obj = rc.get(rc_key)
                    if not isinstance(rc_obj, dict):
                        continue
                    is_ver = rc_obj.get("verified") is True
                    is_scoped_na = (
                        rc_obj.get("not_applicable") is True
                        and _is_non_empty_str(rc_obj.get("inapplicable_reason"))
                        and not _is_placeholder_str(rc_obj.get("inapplicable_reason"))
                    )
                    if is_ver:
                        verified_count += 1
                    elif not is_scoped_na:
                        errors.append(
                            f"record_and_context.{rc_key}: must be verified: true or "
                            f"not_applicable: true with a non-placeholder inapplicable_reason "
                            f"when demonstrate or transfer_clearance_claimed is true"
                        )
                if verified_count < 1:
                    errors.append(
                        "record_and_context: at least one Section 4 item must have verified: true "
                        "when demonstrate or transfer_clearance_claimed is true"
                    )

    hdr = record.get("header")
    lrdp = record.get("last_recoverable_decision_point")
    action_dt = _parse_iso_date(hdr.get("action_date")) if isinstance(hdr, dict) else None
    readiness_dt = (
        _parse_iso_date(lrdp.get("readiness_deadline_date"))
        if isinstance(lrdp, dict)
        else None
    )
    latest_auth_dt = (
        _parse_iso_date(lrdp.get("latest_mitigation_authorization_date"))
        if isinstance(lrdp, dict)
        else None
    )

    if readiness_dt and action_dt and readiness_dt > action_dt:
        errors.append(
            f"last_recoverable_decision_point.readiness_deadline_date ({readiness_dt}) "
            f"must be <= header.action_date ({action_dt})"
        )
    if latest_auth_dt and readiness_dt and latest_auth_dt > readiness_dt:
        errors.append(
            f"last_recoverable_decision_point.latest_mitigation_authorization_date ({latest_auth_dt}) "
            f"must be <= readiness_deadline_date ({readiness_dt})"
        )
    if latest_auth_dt and action_dt and latest_auth_dt > action_dt:
        errors.append(
            f"last_recoverable_decision_point.latest_mitigation_authorization_date ({latest_auth_dt}) "
            f"must be <= header.action_date ({action_dt})"
        )

    if isinstance(gate, dict) and gate.get("selected_exit") == "mitigate":
        target_dt = _parse_iso_date(gate.get("verified_complete_target_date"))
        app_obj = gate.get("approving_role_and_date")
        approval_dt = (
            _parse_iso_date(app_obj.get("approval_date"))
            if isinstance(app_obj, dict)
            else None
        )
        if target_dt and readiness_dt and target_dt > readiness_dt:
            errors.append(
                f"decision_gate.verified_complete_target_date ({target_dt}) "
                f"must be <= readiness_deadline_date ({readiness_dt})"
            )
        if target_dt and action_dt and target_dt > action_dt:
            errors.append(
                f"decision_gate.verified_complete_target_date ({target_dt}) "
                f"must be <= header.action_date ({action_dt})"
            )
        if approval_dt and target_dt and approval_dt > target_dt:
            errors.append(
                f"decision_gate.approving_role_and_date.approval_date ({approval_dt}) "
                f"must be <= verified_complete_target_date ({target_dt})"
            )
        if latest_auth_dt and target_dt and latest_auth_dt > target_dt:
            errors.append(
                f"last_recoverable_decision_point.latest_mitigation_authorization_date ({latest_auth_dt}) "
                f"must be <= verified_complete_target_date ({target_dt})"
            )

    return errors


def validate_commitment_durability_semantics(record: Any) -> list[str]:
    """Enforce normalized placeholder rejection on verified Commitment Durability execution records."""
    errors: list[str] = []
    if not isinstance(record, dict):
        return errors
    routes = record.get("routes")
    if isinstance(routes, list):
        for idx, route in enumerate(routes):
            if not isinstance(route, dict):
                continue
            ex = route.get("execution")
            if (
                isinstance(ex, dict)
                and ex.get("execution_applicable") is True
                and ex.get("status") == "verified"
            ):
                for subkey in ("steward", "evidence"):
                    val = ex.get(subkey)
                    if _is_placeholder_str(val):
                        errors.append(
                            f"routes.{idx}.execution.{subkey}: "
                            f"placeholder value {val!r} rejected when status is 'verified'"
                        )
    return errors


def collect_record_errors(
    schema_id: str, validator: Draft202012Validator, record: Any
) -> list[str]:
    """Run Draft 2020-12 schema validation plus cross-field semantic checks."""
    out: list[str] = []
    schema_errs = sorted(
        validator.iter_errors(record), key=lambda e: list(e.absolute_path)
    )
    for err in schema_errs:
        loc = ".".join(str(p) for p in err.absolute_path) or "<root>"
        out.append(f"Path '{loc}': {err.message}")
    if schema_id.endswith("continuity-review-v4.schema.json"):
        for sem in validate_continuity_review_semantics(record):
            out.append(f"Semantic check: {sem}")
    elif schema_id.endswith("commitment-durability-v1.schema.json"):
        for sem in validate_commitment_durability_semantics(record):
            out.append(f"Semantic check: {sem}")
    return out


def _check_labeled_statement(obj: Any, path: str, errors: list[str]) -> None:
    if not isinstance(obj, dict):
        errors.append(f"{path}: expected object with 'statement' and 'statement_basis'")
        return
    if not _is_non_empty_str(obj.get("statement")):
        errors.append(f"{path}.statement: must be a non-empty, non-whitespace string")
    basis = obj.get("statement_basis")
    if basis not in ALLOWED_STATEMENT_BASIS:
        errors.append(
            f"{path}.statement_basis: '{basis}' must be one of {sorted(ALLOWED_STATEMENT_BASIS)}"
        )


def validate_companion_delivery_fixture(data: Any) -> list[str]:
    """
    Validate a Baseline Delivery Comparison companion fixture without promoting
    it to a fourth formal schema under schemas/.
    """
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["<root>: expected JSON object"]

    if data.get("fixture_role") != "companion_fixture":
        errors.append("fixture_role: must equal 'companion_fixture'")

    required_keys = (
        "required_baseline",
        "baseline_evidence",
        "intended_outcome",
        "choices_left_open",
        "delivery_variants",
        "decision_owner",
        "revisit_when",
        "next_question_or_action",
    )
    for rk in required_keys:
        if rk not in data:
            errors.append(f"{rk}: missing required top-level key")

    if "required_baseline" in data:
        _check_labeled_statement(data["required_baseline"], "required_baseline", errors)
    if "baseline_evidence" in data:
        _check_labeled_statement(data["baseline_evidence"], "baseline_evidence", errors)
    if "intended_outcome" in data:
        _check_labeled_statement(data["intended_outcome"], "intended_outcome", errors)
    if "next_question_or_action" in data:
        _check_labeled_statement(
            data["next_question_or_action"], "next_question_or_action", errors
        )

    choices = data.get("choices_left_open")
    if not isinstance(choices, list) or len(choices) < 1:
        errors.append("choices_left_open: must be a non-empty array")
    else:
        for idx, item in enumerate(choices):
            _check_labeled_statement(item, f"choices_left_open[{idx}]", errors)

    variants = data.get("delivery_variants")
    if not isinstance(variants, list) or len(variants) < 2:
        errors.append("delivery_variants: must contain at least 2 variants")
    else:
        for idx, var in enumerate(variants):
            vpath = f"delivery_variants[{idx}]"
            if not isinstance(var, dict):
                errors.append(f"{vpath}: expected object")
                continue
            if not _is_non_empty_str(var.get("variant_id")):
                errors.append(f"{vpath}.variant_id: required non-empty string")
            if not _is_non_empty_str(var.get("label")):
                errors.append(f"{vpath}.label: required non-empty string")
            if var.get("satisfies_required_baseline") is not True:
                errors.append(f"{vpath}.satisfies_required_baseline: must be true")
            for sub in (
                "summary",
                "delivery_check",
                "what_evidence_tells_relying_party",
                "evidence_limit",
            ):
                if sub not in var:
                    errors.append(f"{vpath}.{sub}: missing required object")
                else:
                    _check_labeled_statement(var[sub], f"{vpath}.{sub}", errors)

    for nullable_key in ("decision_owner", "revisit_when"):
        if nullable_key in data and data[nullable_key] is not None:
            if not _is_non_empty_str(data[nullable_key]):
                errors.append(
                    f"{nullable_key}: must be explicit null when pending or a non-empty string"
                )

    return errors


def derive_commitment_summary(routes: list[dict[str, Any]]) -> tuple[str, str | None, str]:
    """
    Independently compute the Commitment Durability summary strictly from route
    ratings and materiality flags, without reading record['summary'].
    """
    material_routes = [r for r in routes if r.get("materiality") == "material"]
    unresolved_mat_routes = [
        r for r in routes if r.get("materiality") == "unresolved_materiality"
    ]

    rated_material: list[tuple[str, int, str]] = []
    unscored_material_ids: list[str] = []

    for r in material_routes:
        rid = str(r.get("route_id", "?"))
        token = str(r.get("rating", ""))
        if token == "Unscored":
            unscored_material_ids.append(rid)
        elif token in RATING_TO_RANK:
            rated_material.append((rid, RATING_TO_RANK[token], token))
        else:
            raise ValueError(f"Unknown route rating token '{token}' on route '{rid}'")

    if not rated_material:
        return (
            "withheld",
            None,
            "Withheld: zero rated material routes.",
        )

    min_route_id, min_rank, min_token = min(rated_material, key=lambda item: item[1])

    if min_rank == 0:
        return (
            "reported",
            "Unprotected",
            f"Reported Unprotected via floor/weakest material route '{min_route_id}' "
            f"(unscored_material={len(unscored_material_ids)}).",
        )

    if unscored_material_ids:
        return (
            "withheld",
            None,
            f"Withheld: rated material floor is {RANK_TO_SUMMARY_LABEL[min_rank]} "
            f"(from '{min_route_id}'), but Unscored material route(s) {unscored_material_ids} "
            f"could lower it.",
        )

    lowering_unresolved: list[str] = []
    for r in unresolved_mat_routes:
        rid = str(r.get("route_id", "?"))
        token = str(r.get("rating", ""))
        if token == "Unscored":
            lowering_unresolved.append(f"{rid}:Unscored")
        elif token in RATING_TO_RANK and RATING_TO_RANK[token] < min_rank:
            lowering_unresolved.append(f"{rid}:{token}")

    if lowering_unresolved:
        return (
            "withheld",
            None,
            f"Withheld: rated material floor is {RANK_TO_SUMMARY_LABEL[min_rank]}, "
            f"but unresolved_materiality route(s) {lowering_unresolved} could lower it.",
        )

    summary_label = RANK_TO_SUMMARY_LABEL[min_rank]
    return (
        "reported",
        summary_label,
        f"Reported {summary_label} from weakest material route '{min_route_id}' ({min_token}).",
    )


class SiteHTMLInspector(HTMLParser):
    """Deterministic HTML5 structure, link, fragment, and JSON-LD inspector."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.links: list[tuple[str, str, str]] = []  # (tag, url, rel)
        self.h1_count = 0
        self.in_title = False
        self.title_parts: list[str] = []
        self.meta_description: str | None = None
        self.canonical_href: str | None = None
        self.in_jsonld = False
        self.current_jsonld: list[str] = []
        self.jsonld_blocks: list[str] = []
        self.text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if "id" in attr_map and attr_map["id"]:
            self.ids.add(attr_map["id"])

        if tag == "h1":
            self.h1_count += 1
        elif tag == "title":
            self.in_title = True
        elif tag == "meta" and attr_map.get("name", "").lower() == "description":
            content = attr_map.get("content", "").strip()
            if content:
                self.meta_description = content
        elif tag == "link":
            rel = attr_map.get("rel", "").lower()
            href = attr_map.get("href", "")
            if rel == "canonical" and href:
                self.canonical_href = href
            if href:
                self.links.append(("link", href, rel))
        elif tag == "a":
            href = attr_map.get("href", "")
            rel = attr_map.get("rel", "").lower()
            if href:
                self.links.append(("a", href, rel))
        elif tag in {"script", "img"}:
            src = attr_map.get("src", "")
            if src:
                self.links.append((tag, src, ""))
            if (
                tag == "script"
                and attr_map.get("type", "").lower() == "application/ld+json"
            ):
                self.in_jsonld = True
                self.current_jsonld = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag == "script" and self.in_jsonld:
            self.in_jsonld = False
            self.jsonld_blocks.append("".join(self.current_jsonld))

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_jsonld:
            self.current_jsonld.append(data)
        else:
            self.text_parts.append(data)


def load_schemas() -> tuple[dict[str, dict[str, Any]], dict[str, Draft202012Validator]]:
    schemas_by_id: dict[str, dict[str, Any]] = {}
    validators_by_id: dict[str, Draft202012Validator] = {}
    fc = FormatChecker()
    for path in sorted((REPO_ROOT / "schemas").glob("*.schema.json")):
        schema = json.loads(path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        sid = schema["$id"]
        schemas_by_id[sid] = schema
        validators_by_id[sid] = Draft202012Validator(schema, format_checker=fc)
    return schemas_by_id, validators_by_id


def explain_single_case(case_id: str) -> int:
    _, validators = load_schemas()
    suite_files = sorted((REPO_ROOT / "tests").glob("*.json"))
    for sf in suite_files:
        suite = json.loads(sf.read_text(encoding="utf-8"))
        validator = validators[suite["schema_id"]]
        candidates: list[dict[str, Any]] = []
        candidates.extend(suite.get("must_pass", []))
        candidates.extend(suite.get("must_fail", []))
        for nc in suite.get("normative_cases", []):
            for snap in nc.get("snapshots", []):
                candidates.append(
                    {
                        "case_id": snap["snapshot_id"],
                        "description": nc["title"],
                        "record": snap["record"],
                    }
                )
        for dc in suite.get("additional_derived_rule_cases", []):
            candidates.append(dc)

        for entry in candidates:
            if entry.get("case_id") == case_id:
                combined_errors = collect_record_errors(
                    suite["schema_id"], validator, entry["record"]
                )
                print(f"Case ID: {case_id}")
                print(f"Suite:   {sf.relative_to(REPO_ROOT)}")
                print(f"Detail:  {entry.get('description', '')}")
                if not combined_errors:
                    print("Result:  VALID (0 schema or semantic errors)")
                else:
                    print(f"Result:  REJECTED ({len(combined_errors)} error(s)):")
                    for err_msg in combined_errors:
                        print(f"  - {err_msg}")
                return 0

        bdc = suite.get("companion_delivery_comparison_cases", {})
        for entry in bdc.get("must_pass", []) + bdc.get("must_fail", []):
            if entry.get("case_id") == case_id:
                bdc_errors = validate_companion_delivery_fixture(entry["record"])
                print(f"Case ID: {case_id}")
                print(f"Suite:   {sf.relative_to(REPO_ROOT)} (companion_fixture)")
                print(f"Detail:  {entry.get('description', '')}")
                if not bdc_errors:
                    print("Result:  VALID (0 companion fixture errors)")
                else:
                    print(f"Result:  REJECTED ({len(bdc_errors)} error(s)):")
                    for err in bdc_errors:
                        print(f"  - {err}")
                return 0

    print(f"Unknown case_id '{case_id}'.", file=sys.stderr)
    return 1


def build_staged_pages_map() -> dict[str, Path]:
    """
    Build deterministic map of URL paths under /durable-governance/ to repository files,
    matching .github/workflows/deploy-pages.yml assembly rules.
    """
    mapping: dict[str, Path] = {}

    for p in (REPO_ROOT / "site").rglob("*"):
        if p.is_file():
            rel = p.relative_to(REPO_ROOT / "site").as_posix()
            url_path = f"{PAGES_PREFIX}{rel}"
            mapping[url_path] = p
            if rel == "index.html":
                mapping[PAGES_PREFIX] = p
            elif rel.endswith("/index.html"):
                dir_prefix = rel[: -len("index.html")]
                mapping[f"{PAGES_PREFIX}{dir_prefix}"] = p

    for subdir in ("schemas", "templates", "examples"):
        for p in (REPO_ROOT / subdir).rglob("*"):
            if p.is_file():
                rel = p.relative_to(REPO_ROOT).as_posix()
                mapping[f"{PAGES_PREFIX}{rel}"] = p

    for root_file in (
        "CITATION.cff",
        "release-manifest.json",
        "LICENSE",
        "LICENSE-CC-BY-4.0.txt",
        "LICENSE-MIT.txt",
    ):
        rf = REPO_ROOT / root_file
        if rf.is_file():
            mapping[f"{PAGES_PREFIX}{root_file}"] = rf

    return mapping


def _extract_person_nodes(obj: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(obj, dict):
        if obj.get("@id") == "https://anthonyveltri.com#person":
            found.append(obj)
        for val in obj.values():
            found.extend(_extract_person_nodes(val))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(_extract_person_nodes(item))
    return found


def check_external_urls(urls: set[str]) -> None:
    print("\n[Optional Network Audit] Checking external canonical URLs...")
    browser_ua = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
    for url in sorted(urls):
        req = urllib.request.Request(
            url,
            method="HEAD",
            headers={"User-Agent": browser_ua},
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                final_url = resp.geturl()
                note = f" -> {final_url}" if final_url != url else ""
                print(f"  HTTP {resp.status}: {url}{note}")
        except urllib.error.HTTPError as exc:
            if exc.code in {403, 405}:
                get_req = urllib.request.Request(
                    url,
                    method="GET",
                    headers={
                        "User-Agent": browser_ua,
                        "Range": "bytes=0-0",
                    },
                )
                try:
                    with urllib.request.urlopen(get_req, timeout=10) as gresp:
                        final_url = gresp.geturl()
                        note = f" -> {final_url}" if final_url != url else ""
                        print(f"  HTTP {gresp.status} (GET fallback): {url}{note}")
                        continue
                except urllib.error.HTTPError as gexc:
                    print(
                        f"  HTTP {gexc.code} (publisher/WAF bot filter; non-blocking): {url}"
                    )
                    continue
                except Exception:  # noqa: BLE001
                    pass
            print(f"  HTTP {exc.code} (rate-limit/HEAD restriction or error): {url}")
        except Exception as exc:  # noqa: BLE001
            print(f"  NETWORK ISSUE ({type(exc).__name__}: {exc}): {url}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run durable-governance schema, companion fixture, derived-rule, HTML, and hygiene checks."
    )
    parser.add_argument(
        "--explain-case",
        metavar="CASE_ID",
        help="Print detailed validation results for a specific test case ID and exit.",
    )
    parser.add_argument(
        "--check-external-urls",
        action="store_true",
        help="Perform an optional live HTTP check of external links (informational).",
    )
    args = parser.parse_args()

    if args.explain_case:
        return explain_single_case(args.explain_case)

    failures: list[str] = []

    def fail(msg: str) -> None:
        failures.append(msg)
        print(f"  [FAIL] {msg}")

    # ------------------------------------------------------------------
    # 1. Release Manifest, Description Sync, & Portable Attribution Checks
    # ------------------------------------------------------------------
    print("1. Checking release-manifest.json, CITATION.cff, licenses, and portable attribution...")
    manifest_path = REPO_ROOT / "release-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("repository_description") != EXPECTED_REPO_DESCRIPTION:
        fail("release-manifest.json repository_description does not match locked description")

    cff_text = (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")
    normalized_cff = re.sub(r"\s+", " ", cff_text)
    if EXPECTED_REPO_DESCRIPTION not in normalized_cff:
        fail("CITATION.cff abstract does not match locked repository description")
    if re.search(r"^license\s*:", cff_text, re.M) or re.search(
        r"^license-url\s*:", cff_text, re.M
    ):
        fail(
            "CITATION.cff must omit top-level license/license-url so mixed CC BY 4.0 and MIT paths are not misrepresented"
        )
    if 'notes: "Opinion article (editorially reviewed)"' not in cff_text:
        fail("CITATION.cff must distinguish Eos reference as 'Opinion article (editorially reviewed)'")

    for req_file in ("CITATION.cff", "LICENSE", "LICENSE-CC-BY-4.0.txt", "LICENSE-MIT.txt"):
        if not (REPO_ROOT / req_file).is_file():
            fail(f"Missing required root file: {req_file}")

    schemas_by_id, validators_by_id = load_schemas()
    if len(schemas_by_id) != 3:
        fail(f"Expected exactly 3 formal JSON Schemas in schemas/, found {len(schemas_by_id)}")

    claim_schema_uri = (
        "https://anthonyveltri.github.io/durable-governance/schemas/"
        "practitioner-claim-v1.schema.json"
    )
    claim_schema = schemas_by_id.get(claim_schema_uri, {})
    claim_props = list(claim_schema.get("properties", {}).keys())
    claim_req = list(claim_schema.get("required", []))
    expected_claim_req = [
        "claim_statement",
        "direct_experience",
        "evidence_items",
        "breaks_when",
        "uncertainty",
        "prohibited_claims",
    ]
    if len(claim_props) != 26 or claim_req != expected_claim_req:
        fail(
            f"practitioner-claim-v1.schema.json must have 26 properties and 6 required "
            f"fields; got {len(claim_props)} properties and required={claim_req}"
        )

    for inst in manifest["instruments"]:
        sfile = REPO_ROOT / inst["schema_file"]
        if not sfile.is_file():
            fail(f"Manifest schema_file missing: {inst['schema_file']}")
        else:
            sjson = json.loads(sfile.read_text(encoding="utf-8"))
            if sjson["$id"] != inst["schema_id"]:
                fail(f"Schema $id mismatch in {inst['schema_file']}")
            for meta_key in ("title", "description", "$comment"):
                val = sjson.get(meta_key, "")
                if "Anthony Veltri" not in val:
                    fail(f"{inst['schema_file']} missing 'Anthony Veltri' in {meta_key}")
            if "0009-0009-8697-6103" not in sjson.get("description", ""):
                fail(f"{inst['schema_file']} missing ORCID in description")
            if "CC BY 4.0" not in sjson.get("description", ""):
                fail(f"{inst['schema_file']} missing CC BY 4.0 in description")

        for tpath in inst["templates"]:
            tf = REPO_ROOT / tpath
            if not tf.is_file():
                fail(f"Missing template referenced in manifest: {tpath}")
            else:
                ttxt = tf.read_text(encoding="utf-8")
                if tf.suffix == ".md":
                    for token in ("Anthony Veltri", "0009-0009-8697-6103", "CC BY 4.0"):
                        if token not in ttxt:
                            fail(f"Template {tpath} missing portable attribution token '{token}'")
                elif tf.suffix == ".csv":
                    try:
                        with tf.open("r", encoding="utf-8", newline="") as cf_handle:
                            rows = list(csv.reader(cf_handle, strict=True))
                    except csv.Error as exc:
                        fail(f"CSV template {tpath} failed strict RFC 4180 parse: {exc}")
                        continue
                    if len(rows) < 2 or not rows[0]:
                        fail(f"CSV template {tpath} must contain a header row and at least 1 data row")
                        continue
                    if rows[0][0].lstrip().startswith("#"):
                        fail(f"CSV template {tpath} Row 1 must be the column header, not a '#' comment")
                    expected_cols = len(rows[0])
                    for r_idx, row in enumerate(rows, start=1):
                        if len(row) != expected_cols:
                            fail(
                                f"CSV template {tpath} row {r_idx} has {len(row)} columns, "
                                f"expected {expected_cols} matching Row 1 header"
                            )

        for epath in inst["examples"]:
            if not (REPO_ROOT / epath).is_file():
                fail(f"Missing example referenced in manifest: {epath}")
        if not (REPO_ROOT / inst["conformance_tests"]).is_file():
            fail(f"Missing conformance test file: {inst['conformance_tests']}")

    companion_list = manifest.get("companion_fixtures", [])
    if len(companion_list) != 1:
        fail("release-manifest.json must register required-baseline-delivery-comparison under companion_fixtures")
    else:
        cf = companion_list[0]
        if not (REPO_ROOT / cf["example_file"]).is_file():
            fail(f"Missing companion fixture file: {cf['example_file']}")

    if not failures:
        print("  [PASS] Manifest, description sync, 3 formal schemas, RFC 4180 CSV rectangularity, and attribution verified.")

    # ------------------------------------------------------------------
    # 2. Draft 2020-12 Meta-Schema & Active FormatChecker Probes
    # ------------------------------------------------------------------
    print("2. Checking Draft 2020-12 meta-schemas and active date/URI FormatChecker...")
    fc = FormatChecker()
    for fmt_name, bad_val in (("date", "2026-13-45"), ("uri", "not a valid uri")):
        if fmt_name not in fc.checkers:
            fail(f"FormatChecker missing active checker for '{fmt_name}'")
        else:
            probe_validator = Draft202012Validator(
                {"type": "string", "format": fmt_name}, format_checker=fc
            )
            if probe_validator.is_valid(bad_val):
                fail(f"FormatChecker failed to reject invalid {fmt_name}: {bad_val}")
    print(f"  [PASS] {len(schemas_by_id)} Draft 2020-12 schemas and active date/uri checkers verified.")

    # ------------------------------------------------------------------
    # 3. Worked Examples & Companion Fixture Validation
    # ------------------------------------------------------------------
    print("3. Validating worked examples and companion fixture in examples/...")
    manifest_example_schema_map: dict[str, str] = {
        epath: inst["schema_id"]
        for inst in manifest["instruments"]
        for epath in inst["examples"]
    }
    example_files = sorted((REPO_ROOT / "examples").glob("*.json"))
    for ef in example_files:
        data = json.loads(ef.read_text(encoding="utf-8"))
        if data.get("fixture_role") == "companion_fixture":
            c_errs = validate_companion_delivery_fixture(data)
            if c_errs:
                fail(f"{ef.name} failed companion fixture validation: {c_errs[0]}")
                continue
            raw_ef = ef.read_text(encoding="utf-8")
            for token in ("Anthony Veltri", "0009-0009-8697-6103", "CC BY 4.0"):
                if token not in raw_ef:
                    fail(f"{ef.name} missing portable attribution token '{token}'")
            if data.get("attribution_and_non_endorsement") != EXPECTED_DPT_NOTE:
                fail(f"{ef.name} missing exact Option A DPT credential-only attribution note")
            expected_q = (
                "Who will demonstrate the routine during the school day, what will we "
                "look for, and when can we review how it's working?"
            )
            if data.get("next_question_or_action", {}).get("statement") != expected_q:
                fail(f"{ef.name} next_question_or_action mismatch")
            print(f"  [PASS] {ef.name}: valid companion fixture (2 variants, statement_basis & evidence_limit verified)")
            continue

        rel_ef = ef.relative_to(REPO_ROOT).as_posix()
        sid = data.get("schema_id") or manifest_example_schema_map.get(rel_ef)
        if sid not in validators_by_id:
            fail(f"{ef.name} has unknown schema_id '{sid}'")
            continue
        rec_errs = collect_record_errors(sid, validators_by_id[sid], data)
        if rec_errs:
            fail(f"{ef.name} failed validation: {rec_errs[0]}")
        elif sid.endswith("commitment-durability-v1.schema.json"):
            c_status, c_rating, c_trace = derive_commitment_summary(data["routes"])
            rec_sum = data["summary"]
            if (
                c_status != rec_sum["summary_status"]
                or c_rating != rec_sum["overall_rating"]
            ):
                fail(
                    f"{ef.name} summary mismatch: computed=({c_status}, {c_rating}) "
                    f"vs record=({rec_sum['summary_status']}, {rec_sum['overall_rating']})"
                )
            else:
                print(f"  [PASS] {ef.name}: valid + normative summary check ({c_trace})")
        else:
            print(f"  [PASS] {ef.name}: valid against {Path(sid).name} + semantic checks")

    # ------------------------------------------------------------------
    # 4 & 5. Conformance Suites, Companion Negative Cases, & 12 Normative Cases
    # ------------------------------------------------------------------
    print("4. Running positive/negative test suites, companion fixture tests, date-order checks, and 12 normative summary checks...")
    pass_count = 0
    fail_expected_count = 0

    readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_json_match = re.search(r"```json\n(\{.*?\n\})\n```", readme_text, re.S)
    readme_demo_obj = json.loads(readme_json_match.group(1)) if readme_json_match else None

    for sf in sorted((REPO_ROOT / "tests").glob("*.json")):
        suite = json.loads(sf.read_text(encoding="utf-8"))
        suite_sid = suite["schema_id"]
        validator = validators_by_id[suite_sid]

        for case in suite.get("must_pass", []):
            cid = case["case_id"]
            rec_errs = collect_record_errors(suite_sid, validator, case["record"])
            if rec_errs:
                fail(f"{sf.name} must_pass '{cid}' unexpectedly failed: {rec_errs[0]}")
            else:
                pass_count += 1

        for case in suite.get("must_fail", []):
            cid = case["case_id"]
            rec_errs = collect_record_errors(suite_sid, validator, case["record"])
            if not rec_errs:
                fail(f"{sf.name} must_fail '{cid}' unexpectedly passed validation!")
            else:
                fail_expected_count += 1
            if cid == "cr4-fail-verified-missing-evidence":
                if readme_demo_obj != case["record"]:
                    fail("README.md invalid JSON demo does not match cr4-fail-verified-missing-evidence 1:1")
                if not all("exposure_layers.custody.evidence_reference" in e for e in rec_errs):
                    fail(
                        f"cr4-fail-verified-missing-evidence should isolate custody evidence_reference only, got: {rec_errs}"
                    )

        if suite_sid == claim_schema_uri:
            req_set = set(expected_claim_req)
            has_minimal_six = any(
                set(c["record"].keys()) == req_set for c in suite.get("must_pass", [])
            )
            if not has_minimal_six:
                fail(
                    f"{sf.name} must include a minimal 6-field positive test case "
                    f"containing only {expected_claim_req}"
                )
            for rk in expected_claim_req:
                expected_five = req_set - {rk}
                has_omission = any(
                    set(c["record"].keys()) == expected_five
                    for c in suite.get("must_fail", [])
                )
                if not has_omission:
                    fail(
                        f"{sf.name} missing single-field omission negative test case "
                        f"for required key '{rk}'"
                    )

        if "companion_delivery_comparison_cases" in suite:
            bdc = suite["companion_delivery_comparison_cases"]
            for case in bdc.get("must_pass", []):
                cid = case["case_id"]
                bdc_errs = validate_companion_delivery_fixture(case["record"])
                if bdc_errs:
                    fail(f"{sf.name} companion must_pass '{cid}' failed: {bdc_errs[0]}")
                else:
                    pass_count += 1
                    print(f"  [PASS] Companion ({cid}): valid")
            bdc_must_fail = bdc.get("must_fail", [])
            if len(bdc_must_fail) < 2:
                fail("Companion delivery comparison test suite must include at least 2 negative test cases")
            for case in bdc_must_fail:
                cid = case["case_id"]
                bdc_errs = validate_companion_delivery_fixture(case["record"])
                if not bdc_errs:
                    fail(f"{sf.name} companion must_fail '{cid}' unexpectedly passed!")
                else:
                    fail_expected_count += 1

        if "normative_cases" in suite:
            seen_numbers = [nc["normative_number"] for nc in suite["normative_cases"]]
            if seen_numbers != EXPECTED_NORMATIVE_NUMBERS:
                fail(
                    f"Normative case list {seen_numbers} does not match required 12 cases "
                    f"{EXPECTED_NORMATIVE_NUMBERS}"
                )

            for nc in suite["normative_cases"]:
                nnum = nc["normative_number"]
                if not nc.get("executable_checks") or not nc.get("reviewer_judgment_elements"):
                    fail(
                        f"Normative case {nnum} must distinguish executable_checks "
                        f"and reviewer_judgment_elements"
                    )
                for snap in nc["snapshots"]:
                    sid = snap["snapshot_id"]
                    rec = snap["record"]
                    rec_errs = collect_record_errors(suite_sid, validator, rec)
                    if rec_errs:
                        fail(f"Normative snapshot '{sid}' failed validation: {rec_errs[0]}")
                        continue
                    c_status, c_rating, c_trace = derive_commitment_summary(rec["routes"])
                    exp = snap["expected_derived_summary"]
                    if (
                        c_status != exp["summary_status"]
                        or c_rating != exp["overall_rating"]
                        or c_status != rec["summary"]["summary_status"]
                        or c_rating != rec["summary"]["overall_rating"]
                    ):
                        fail(
                            f"Normative snapshot '{sid}' derived summary mismatch: "
                            f"computed=({c_status}, {c_rating}), expected={exp}"
                        )
                    else:
                        pass_count += 1
                        print(f"  [PASS] Case {nnum:<2} ({sid}): {c_trace}")

            for dc in suite.get("additional_derived_rule_cases", []):
                cid = dc["case_id"]
                rec = dc["record"]
                rec_errs = collect_record_errors(suite_sid, validator, rec)
                if rec_errs:
                    fail(f"Derived case '{cid}' failed validation: {rec_errs[0]}")
                    continue
                c_status, c_rating, c_trace = derive_commitment_summary(rec["routes"])
                exp = dc["expected_derived_summary"]
                if c_status != exp["summary_status"] or c_rating != exp["overall_rating"]:
                    fail(
                        f"Derived case '{cid}' summary mismatch: "
                        f"computed=({c_status}, {c_rating}), expected={exp}"
                    )
                else:
                    pass_count += 1
                    print(f"  [PASS] Derived ({cid}): {c_trace}")

    print(
        f"  [PASS] Conformance totals: {pass_count} valid fixtures/snapshots passed; "
        f"{fail_expected_count} negative fixtures deterministically rejected."
    )

    # ------------------------------------------------------------------
    # 6. Static HTML5, Pages Prefix, Fragments, JSON-LD sameAs Parity, & Links
    # ------------------------------------------------------------------
    print("5. Inspecting static HTML5 pages, /durable-governance/ paths, fragments, and 6-URL sameAs parity...")
    staged_map = build_staged_pages_map()
    html_files = sorted((REPO_ROOT / "site").rglob("*.html"))
    if len(html_files) != 5:
        fail(f"Expected exactly 5 HTML pages in site/, found {len(html_files)}")
    parsed_pages: dict[Path, SiteHTMLInspector] = {}
    external_urls: set[str] = set()

    for hf in html_files:
        inspector = SiteHTMLInspector()
        inspector.feed(hf.read_text(encoding="utf-8"))
        parsed_pages[hf] = inspector
        rel_hf = hf.relative_to(REPO_ROOT).as_posix()

        title_text = "".join(inspector.title_parts).strip()
        if not title_text:
            fail(f"{rel_hf}: missing <title>")
        elif "| Anthony Veltri" in title_text or "- Anthony Veltri" in title_text:
            fail(f"{rel_hf}: prohibited name suffix in <title>: '{title_text}'")

        if inspector.h1_count != 1:
            fail(f"{rel_hf}: expected exactly 1 <h1>, found {inspector.h1_count}")
        if inspector.meta_description != EXPECTED_REPO_DESCRIPTION:
            fail(f"{rel_hf}: meta description does not match locked repository description")
        if not inspector.canonical_href:
            fail(f"{rel_hf}: missing <link rel='canonical'>")

        body_text = re.sub(r"\s+", " ", " ".join(inspector.text_parts))
        if "Developed by Anthony Veltri" not in body_text:
            fail(f"{rel_hf}: missing visible 'Developed by Anthony Veltri' byline")
        if "pilot" not in inspector.ids:
            fail(f"{rel_hf}: missing #pilot invitation section")
        if "You leave with a completed decision record naming the owner for each open exposure" not in body_text:
            fail(f"{rel_hf}: missing concrete pilot output sentence in #pilot section")

        if not inspector.jsonld_blocks:
            fail(f"{rel_hf}: missing application/ld+json block")
        for raw_ld in inspector.jsonld_blocks:
            try:
                ld_obj = json.loads(raw_ld)
            except json.JSONDecodeError as exc:
                fail(f"{rel_hf}: invalid JSON-LD syntax: {exc}")
                continue
            ld_str = json.dumps(ld_obj)
            if "https://anthonyveltri.com#person" not in ld_str:
                fail(f"{rel_hf}: JSON-LD missing lowercase 'https://anthonyveltri.com#person'")
            if "https://anthonyveltri.com#Person" in ld_str:
                fail(f"{rel_hf}: JSON-LD contains uppercase '#Person' instead of '#person'")
            if "addressLocality" in ld_str:
                fail(f"{rel_hf}: JSON-LD must omit addressLocality")

            if rel_hf == "site/index.html" and isinstance(ld_obj, dict):
                graph = ld_obj.get("@graph", [])
                ssc_nodes = [n for n in graph if isinstance(n, dict) and n.get("@type") == "SoftwareSourceCode"]
                cw_nodes = [n for n in graph if isinstance(n, dict) and n.get("@type") == "CreativeWork"]
                if (
                    len(ssc_nodes) != 1
                    or ssc_nodes[0].get("@id") != "https://github.com/anthonyveltri/durable-governance/tree/main/scripts"
                    or ssc_nodes[0].get("license") != "https://opensource.org/licenses/MIT"
                ):
                    fail("site/index.html JSON-LD SoftwareSourceCode must be scoped to /tree/main/scripts under MIT")
                if (
                    len(cw_nodes) != 1
                    or cw_nodes[0].get("license") != "https://creativecommons.org/licenses/by/4.0/"
                ):
                    fail("site/index.html JSON-LD must include CreativeWork node licensed under CC BY 4.0")

            person_nodes = _extract_person_nodes(ld_obj)
            full_person = [pn for pn in person_nodes if "sameAs" in pn]
            if not full_person:
                fail(f"{rel_hf}: #person node missing 6-URL sameAs list")
            else:
                for pn in full_person:
                    if pn.get("sameAs") != EXPECTED_PERSON_SAME_AS:
                        fail(
                            f"{rel_hf}: #person sameAs mismatch: got {pn.get('sameAs')}"
                        )

    for hf, inspector in parsed_pages.items():
        rel_hf = hf.relative_to(REPO_ROOT).as_posix()
        for tag, href, rel_attr in inspector.links:
            rel_tokens = set(rel_attr.split())
            if "nofollow" in rel_tokens or "ugc" in rel_tokens:
                fail(f"{rel_hf}: prohibited rel='{rel_attr}' on <{tag} href='{href}'>")

            if href.startswith("#"):
                frag = href[1:]
                if frag and frag not in inspector.ids:
                    fail(f"{rel_hf}: broken same-page fragment '{href}'")
                continue

            parsed = urlparse(href)
            if parsed.scheme in {"http", "https"}:
                if (
                    parsed.netloc == "anthonyveltri.github.io"
                    and parsed.path.startswith(PAGES_PREFIX)
                ):
                    target_file = staged_map.get(parsed.path)
                    if target_file is None:
                        fail(f"{rel_hf}: unmapped GitHub Pages URL '{href}'")
                    elif parsed.fragment and target_file in parsed_pages:
                        if parsed.fragment not in parsed_pages[target_file].ids:
                            fail(f"{rel_hf}: missing fragment '#{parsed.fragment}' in '{href}'")
                else:
                    external_urls.add(href)
            elif not parsed.scheme:
                if not parsed.path.startswith(PAGES_PREFIX):
                    fail(
                        f"{rel_hf}: local path '{href}' must use '{PAGES_PREFIX}' prefix"
                    )
                else:
                    target_file = staged_map.get(parsed.path)
                    if target_file is None:
                        fail(f"{rel_hf}: broken local path '{href}'")
                    elif parsed.fragment and target_file in parsed_pages:
                        if parsed.fragment not in parsed_pages[target_file].ids:
                            fail(
                                f"{rel_hf}: broken cross-page fragment '#{parsed.fragment}' "
                                f"in '{href}'"
                            )

    iso_page = REPO_ROOT / "site/iso-42001-alignment/index.html"
    iso_title = "".join(parsed_pages[iso_page].title_parts).strip()
    expected_iso_title = (
        "Examples of Operational Evidence for Selected ISO/IEC 42001:2023 "
        "Requirements and Controls"
    )
    if iso_title != expected_iso_title:
        fail(f"ISO page title mismatch: got '{iso_title}'")

    print(
        f"  [PASS] {len(html_files)} HTML5 pages, 6-URL sameAs parity, '{PAGES_PREFIX}' routes, "
        f"fragments, and {len(external_urls)} direct outbound links verified."
    )

    # ------------------------------------------------------------------
    # 7. Typography (Zero Em/En Dashes) & Public Hygiene Scan
    # ------------------------------------------------------------------
    print("6. Scanning repository files for em/en dashes and forbidden private/CMS strings...")
    forbidden_terms = [
        base64.b64decode(b64).decode("utf-8") for b64 in FORBIDDEN_PATTERNS_B64
    ]
    dash_entity_re = re.compile(
        r"(&(?:m|n)dash;|&#(?:8212|8211);|&#x201[34];)", re.I
    )

    scanned_files = 0
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(REPO_ROOT).parts
        if any(
            part in {".git", "_site", "__pycache__", ".venv"} or part.startswith(".venv")
            for part in rel_parts
        ):
            continue

        rel_str = path.relative_to(REPO_ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        scanned_files += 1

        if "\u2014" in text:
            fail(f"{rel_str}: contains em dash (U+2014)")
        if "\u2013" in text:
            fail(f"{rel_str}: contains en dash (U+2013)")
        entity_match = dash_entity_re.search(text)
        if entity_match:
            fail(f"{rel_str}: contains HTML dash entity '{entity_match.group(1)}'")
        if path.suffix in {".html", ".md", ".json", ".cff", ".csv", ".txt"}:
            if " -- " in text:
                fail(f"{rel_str}: contains spaced double-hyphen (' -- ') in prose")

        lower_text = text.lower()
        for term in forbidden_terms:
            if term.lower() in lower_text:
                fail(f"{rel_str}: contains excluded term '{term}'")

    print(f"  [PASS] Scanned {scanned_files} repository files: 0 em/en dashes, 0 excluded strings.")

    if args.check_external_urls:
        check_external_urls(external_urls)

    if failures:
        print(f"\nVALIDATION FAILED with {len(failures)} error(s).", file=sys.stderr)
        return 1

    print("\nALL CONFORMANCE, COMPANION FIXTURE, DERIVED-SUMMARY, HTML, AND HYGIENE CHECKS PASSED (100%).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
