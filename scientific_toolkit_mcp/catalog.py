"""Explicit catalog: original repositories remain independent and unchanged."""

from typing import Any

REPOSITORIES = (
    {
        "name": "axiomize",
        "role": "Model specification, simulation, falsification, and numerical verification",
        "interface": "axiomize CLI (also has its own MCP server)",
        "tools": ["axiomize_intake", "axiomize_model"],
    },
    {
        "name": "scientific-computing-system",
        "role": "Pure-Python computational science and statistics",
        "interface": "cds CLI",
        "tools": ["cds_stats"],
    },
    {
        "name": "scientific-computing-system-2.0",
        "role": "NumPy/SciPy-backed scientific computing",
        "interface": "cds2 CLI",
        "tools": ["cds2_stats"],
    },
    {
        "name": "plan-auditor",
        "role": "Independent agent plan verification and completion gating",
        "interface": "plan-auditor CLI; audit execution requires explicit local opt-in",
        "tools": ["plan_auditor_inspect", "plan_auditor_audit"],
    },
    {
        "name": "quantum-reasoning-skill",
        "role": "Model-agnostic reasoning protocol; package contract verification",
        "interface": "quantum-reasoning CLI (inspector, not an LLM)",
        "tools": ["quantum_skill_validate"],
    },
    {
        "name": "axiomize-quantum-skills-2.0",
        "role": "Bundled Axiomize plus quantum-inspired branching; no duplicate Axiomize MCP registration",
        "interface": "axiomize-reason CLI",
        "tools": ["axiomize_reason_score"],
    },
    {
        "name": "eq-layer",
        "role": "Intent, affect, and conversational control selection; not scientific validation",
        "interface": "eq-layer CLI, local heuristic/learned routing",
        "tools": ["eq_layer_route"],
    },
    {
        "name": "literature-evidence-mcp",
        "role": "Evidence-provenance-first scientific literature search, quote verification, and methodology screening",
        "interface": "literature-evidence-mcp stdio MCP server; live search requires network access",
        "tools": ["literature_evidence_search", "literature_evidence_verify_quote"],
    },
    {
        "name": "nomosguard",
        "repository": "evidence-ledger-policy-gate",
        "role": "Deterministic security reasoning: hash-chained evidence ledger, rule engine, fail-closed policy gate",
        "interface": "python -m nomosguard.mcp_stdio; deterministic, no model calls",
        "tools": ["nomosguard_decide"],
    },
    {
        "name": "scientific-reasoning-auditor",
        "role": "Scientific manuscript reasoning and evidence-graph screening",
        "interface": "sra CLI; offline audit of inline Markdown",
        "tools": ["sra_audit_manuscript"],
    },
    {
        "name": "polyglot-python",
        "role": "Deterministic translation of localized Python keywords",
        "interface": "Independent polyglot-python CLI",
        "tools": [],
    },
    {
        "name": "polyglot-code-guard",
        "role": "Build and test evidence verification for local projects",
        "interface": "Independent polyguard CLI",
        "tools": [],
    },
    {
        "name": "repocraft",
        "repository": "deterministic-recipe-scaffolder",
        "role": "Deterministic Python project scaffolding from validated specifications",
        "interface": "Independent repocraft CLI",
        "tools": [],
    },
)


def _copy_catalog_value(value: Any) -> Any:
    """Copy a JSON-like catalog value (dict/list containers, scalar leaves)."""
    if isinstance(value, dict):
        return {key: _copy_catalog_value(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_copy_catalog_value(item) for item in value]
    return value


def catalog() -> list[dict]:
    # A shallow dict() would share the nested "tools" lists with REPOSITORIES,
    # so one caller appending to a returned entry would change later responses.
    # "name" is the distribution/module identity the gateway runs; two
    # entries live in differently named repositories, so the URL comes
    # from the explicit repository slug when present.
    return [{**_copy_catalog_value(item),
             "url": f"https://github.com/Furox-Art/{item.get('repository', item['name'])}"}
            for item in REPOSITORIES]
