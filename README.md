# Furox Scientific Toolkit — MCP Gateway

[![npm version](https://img.shields.io/npm/v/scientific-toolkit.svg)](https://www.npmjs.com/package/scientific-toolkit)
[![PyPI](https://img.shields.io/pypi/v/scientific-toolkit.svg)](https://pypi.org/project/scientific-toolkit/)

**Provider-neutral Model Context Protocol gateway with 10 adapters and a catalog of 13 public Furox-Art projects.**
The upstream packages stay independent, with their original names and version histories.
This repository is an integration hub, not a merge of source trees.

Project website: [Furox Scientific Toolkit](https://www.furoxscientifictoolkit.lovie.me/).
Published Python package: [scientific-toolkit on PyPI](https://pypi.org/project/scientific-toolkit/).

## Names

The repository, PyPI project, import module and console script use different
spellings. They all refer to this one gateway.

| Surface | Name |
| --- | --- |
| GitHub repository | `scientific-toolkit` |
| PyPI project | `scientific-toolkit` |
| Python import | `scientific_toolkit_mcp` |
| Console script | `scientific-toolkit` |
| Legacy console script | `scientific-toolkit-mcp` |
| Source version | 0.5.1 |

The distribution is published as `scientific-toolkit`. The legacy
`scientific-toolkit-mcp` project remains available for existing installs;
both point to the same import module `scientific_toolkit_mcp`.

The earlier `furox-scientific-toolkit-mcp` project was removed from PyPI and is
no longer installable; `scientific-toolkit` replaces it with the same import
name and console script.

**Status:** local stdio and authenticated stateless Streamable HTTP transports
are implemented. The public Render deployment
[`https://scientific-toolkit.onrender.com/health`](https://scientific-toolkit.onrender.com/health)
publishes only `status`, `service` and `transport`, not a version or tool
inventory, so it cannot attest which release is deployed. The path-filtered
`real-upstream` workflow checks that endpoint and the anonymous-401 refusal
of MCP calls; those checks prove deployment plumbing, **not** scientific
correctness or external Claude/ChatGPT client login.
The 0.5.1 source is awaiting deployment verification on that service. OAuth
issuer/JWKS remains **not configured**.

## Public projects and MCP adapters

| Public repository | Role | MCP tool(s) |
| --- | --- | --- |
| [axiomize](https://github.com/Furox-Art/axiomize) | Scientific models and verification | `axiomize_intake`, `axiomize_model` |
| [scientific-computing-system](https://github.com/Furox-Art/scientific-computing-system) | Pure-Python numerical computation | `cds_stats` |
| [scientific-computing-system-2.0](https://github.com/Furox-Art/scientific-computing-system-2.0) | NumPy/SciPy computation | `cds2_stats` |
| [plan-auditor](https://github.com/Furox-Art/plan-auditor) | Independent execution verification | `plan_auditor_inspect`, `plan_auditor_audit` |
| [quantum-reasoning-skill](https://github.com/Furox-Art/quantum-reasoning-skill) | Reasoning protocol/skill inspector | `quantum_skill_validate` |
| [axiomize-quantum-skills-2.0](https://github.com/Furox-Art/axiomize-quantum-skills-2.0) | Bundled modeling + branch-scoring controller | `axiomize_reason_score` |
| [eq-layer](https://github.com/Furox-Art/eq-layer) | Response-control and intent routing | `eq_layer_route` |
| [literature-evidence-mcp](https://github.com/Furox-Art/literature-evidence-mcp) | Literature search and evidence-provenance checks over MCP stdio | `literature_evidence_search`, `literature_evidence_verify_quote` |
| [evidence-ledger-policy-gate](https://github.com/Furox-Art/evidence-ledger-policy-gate) | Deterministic security reasoning, evidence ledger and fail-closed policy gate | `nomosguard_decide` |
| [scientific-reasoning-auditor](https://github.com/Furox-Art/scientific-reasoning-auditor) | Offline Markdown manuscript and evidence screening | `sra_audit_manuscript` |
| [polyglot-python](https://github.com/Furox-Art/polyglot-python) | Localized Python keywords | Independent CLI |
| [polyglot-code-guard](https://github.com/Furox-Art/polyglot-code-guard) | Local build and test verification | Independent CLI |
| [deterministic-recipe-scaffolder](https://github.com/Furox-Art/deterministic-recipe-scaffolder) | Python project scaffolding from validated specs | Independent CLI |

`axiomize-quantum-skills-2.0` already packages Axiomize, so this hub does **not**
register its Axiomize MCP tools a second time. `quantum-reasoning-skill` is a skill
protocol, not a quantum computer or a validated performance improvement. EQ-Layer is
communication-control infrastructure, not a scientific data validator. The two MCP-native
upstreams are driven over stdio by the gateway; `literature_evidence_search` needs
network access. Quote verification, evidence-ledger-policy-gate decisions, and manuscript audits run locally.
For manuscript audits, send inline Markdown in the `content` field (up to 12,000 characters).
The audit returns advisory findings with evidence references. The three independent
developer CLIs are listed in the catalog and installed separately. In
`toolkit_catalog` output the MCP-native rows keep their distribution/module
identity (`literature-evidence-mcp`, `nomosguard`); `repocraft` is an
independent CLI row with an empty tool list. The links above point at their
repositories.

## Local installation

Requires **Python 3.11+**. Install the published MCP gateway from PyPI,
or install it in editable mode from a source checkout for development:

```sh
python -m pip install scientific-toolkit
# For a source checkout instead: python -m pip install -e .
# Select upstream packages you actually need:
python -m pip install axiomize scientific-computing-system
python -m pip install scientific-computing-system-2.0
python -m pip install plan-auditor quantum-reasoning-skill eq-layer
python -m pip install literature-evidence-mcp evidence-ledger-policy-gate scientific-reasoning-auditor
# The bundled Axiomize/quantum package may replace the standalone
# Axiomize CLI. Install it in a separate environment (below).
python -m scientific_toolkit_mcp
```

To enable the bundled reasoning controller separately, create a dedicated virtual
environment and install `axiomize-quantum-skills-2.0` there. Then set
`SCITOOL_REASON_BIN` to that environment's `axiomize-reason` executable.
This avoids the shared `axiomize` CLI clashing with standalone Axiomize.

The final command starts an **MCP stdio process**. It waits for JSON-RPC requests on
stdin and writes JSON-RPC only to stdout; it is not a text chat or HTTP server.

**Any compatible local stdio MCP client:** add this server to your MCP
configuration (adjust `python` or use the absolute path to the correct venv Python):

```json
{
  "mcpServers": {
    "scientific-toolkit": {
      "command": "python",
      "args": ["-m", "scientific_toolkit_mcp"]
    }
  }
}
```

In a running MCP client, call `toolkit_catalog` to see all 13 projects, and
`toolkit_doctor` to check which upstream executables and module servers are installed. Missing packages
produce explicit `NOT_INSTALLED` errors rather than fabricated data.

The npm package provides a command for the matching Python install. It requires
Node.js >=18, and the installed Python distribution version must exactly equal the
npm package version. Install the Python package in an active environment, then
install the Node command with `npm install -g scientific-toolkit`. Set
`SCITOOL_PYTHON` to select a Python executable.

## Remote MCP: provider-neutral Streamable HTTP

The 13-project catalog is available through compatible remote MCP clients using
`POST /mcp` (stateless JSON-RPC), when authenticated. `GET /health` is public.
A Render deployment currently serves `https://scientific-toolkit.onrender.com/mcp`;
use the private credential configured in Render and **never publish that token**.
To run your own instance instead:

```sh
# Generate a long random secret outside the repo and store it as a provider secret.
# Supply SCITOOL_MCP_BEARER_TOKEN through environment configuration.
python -m scientific_toolkit_mcp.http_server
```

Authentication is required: set `SCITOOL_MCP_BEARER_TOKEN` (nonempty, kept
outside Git), or configure OAuth instead (below) — with OAuth configured the
bearer token is not required.
Optional variables: `PORT` (default `8000`) and `SCITOOL_ALLOWED_ORIGINS`
(comma-separated exact origin URLs). **No web origin is allowed by default.**
Non-browser clients normally omit `Origin`; browser-origin requests require a
configured allowlist entry and receive restricted CORS headers. Do not put
bearer secrets in browser JavaScript or check them into a Git repository.
Set `SCITOOL_TRUST_PROXY=1` only when a reverse proxy appends the peer address
to a single `X-Forwarded-For` header; rate limiting then keys on its rightmost
valid address instead of the proxy's socket address. Leave it unset when
clients can reach the server directly.
Use TLS/HTTPS at the hosting reverse proxy and restrict access to trusted users.

Remote clients must support **MCP Streamable HTTP and an explicit bearer-token
header**. Use the URL `https://YOUR-HOST/mcp` and set
`Authorization: Bearer YOUR_SECRET` in that client's supported configuration.
Some clients require OAuth discovery/registration instead and therefore **cannot
connect directly** to this bearer-only server without an OAuth-compatible proxy.
This is a client capability distinction, not a Claude/ChatGPT/Cursor restriction.

The `toolkit_catalog` covers all 13 projects. Authenticated HTTP clients
may call the **read-only** `plan_auditor_inspect` only after the administrator
configures `SCITOOL_WORKSPACE_DIR` to a trusted existing project directory.
`plan_auditor_audit` can execute arbitrary project verification code and therefore
remains **local-only** (14 remote tools out of 15 local tools). Setting
`SCITOOL_ALLOW_AUDIT_EXECUTION=1` does **not** override this HTTP safeguard. Missing upstream CLI packages return
`NOT_INSTALLED`, never a fabricated PASS. Install the desired upstream packages
in your deployment and use isolated environments for colliding Axiomize CLIs.
No hosting fees are necessary to use the local stdio gateway.

### Portability

- Local: Claude Desktop, Cursor, Codex, and other stdio-capable MCP clients
  (configure each with its own supported launcher settings). This is protocol-level
  portability, not proof that a particular client's end-to-end setup was tested.
- Remote: any Streamable-HTTP MCP client that accepts a custom bearer header.
- Model-agnostic: the MCP server performs no proprietary LLM calls or inference.
- Cross-application compatibility still requires live client-specific testing.

## Optional executable overrides

For independent virtual environments, set environment variables to **executable
paths only**, not commands with arguments:

| Environment variable | Default executable |
| --- | --- |
| `SCITOOL_AXIOMIZE_BIN` | `axiomize` |
| `SCITOOL_CDS_BIN` | `cds` |
| `SCITOOL_CDS2_BIN` | `cds2` |
| `SCITOOL_AUDITOR_BIN` | `plan-auditor` |
| `SCITOOL_QUANTUM_BIN` | `quantum-reasoning` |
| `SCITOOL_REASON_BIN` | `axiomize-reason` |
| `SCITOOL_EQ_BIN` | `eq-layer` |
| `SCITOOL_LIT_EVIDENCE_BIN` | `literature-evidence-mcp` |
| `SCITOOL_SRA_BIN` | `sra` |
| `SCITOOL_NOMOSGUARD_BIN` | the running Python interpreter (`python -m nomosguard.mcp_stdio`) |

`SCITOOL_STARTUP_PROBE=1` additionally runs the production probe against the
HTTP server shortly after startup. It is a disabled-by-default diagnostic and
is not an executable override.

### Upstream distribution pins

The bundled Axiomize variant installs its own top-level `axiomize` module, so
an isolated install directory that reaches `sys.path` (for example through
`PYTHONPATH`) can silently replace the standalone Axiomize distribution. The
gateway therefore treats `axiomize` as a **pinned distribution**: when more than
one `sys.path` entry provides the `axiomize` module, `axiomize` tool calls fail
with a loud `BAD_CONFIGURATION` error instead of running whichever distribution
happens to come first. `SCITOOL_PIN_AXIOMIZE` additionally pins the exact
expected version (for example `SCITOOL_PIN_AXIOMIZE=1.12.5`), and a resolved
version that differs fails the call. A missing executable still reports
`NOT_INSTALLED`.

### Verification safety

The Plan Auditor `audit` operation executes the plan's configured checks. It is
**disabled by default**. To opt in for a trusted local workspace, configure both:

- `SCITOOL_WORKSPACE_DIR`: an already-existing trusted project directory
- `SCITOOL_ALLOW_AUDIT_EXECUTION=1`: grants the audit tool permission to run those checks

`plan_auditor_inspect` also requires the configured workspace but does not
assert task completion. All executable commands use fixed allowlisted command
forms and `subprocess` **without a shell**. No user-selected paths or arbitrary
command strings are accepted via MCP. Restrict access to the client session:
the HTTP gateway requires authentication and never exposes the executable audit tool.
It exposes read-only plan inspection only for a configured trusted workspace.

## Scope, evidence, and limitations

- Axiomize `model` operations require the actual upstream Model IR request; the
  gateway does not invent missing model assumptions or validation outcomes.
- The two numerical packages have independent statistics adapters; their
  outputs and numerical algorithms are not silently conflated.
- Each subprocess response includes an exit code (CLI responses also carry a
  `stdout` field; MCP subprocess responses carry `calls[].text` instead).
  Nonzero exit codes are MCP errors, and `UNKNOWN` is never promoted to a
  successful verification.
- The bundled reasoning tool's thresholds remain uncalibrated reference defaults.
- Any compatible AI client can serve as an **orchestrator**, not the validator:
  scientific claims still require reproducible numerical and empirical evidence.
- This repo does not represent an incorporated legal company or promise Claude
  startup program eligibility. No deployment costs have been paid.

## Tests

```sh
python -m pip install -e ".[test,oauth]"
python -m pytest -q -rs tests/
```

The `test` extra is declared in `pyproject.toml` and matches the CI install
(pytest, pytest-cov, `mcp>=2.3.0,<3` and setuptools); the `oauth` extra is also
required because the OAuth tests import PyJWT. The e2e tests additionally
need real upstream installs: CI first runs `scripts/render-build.sh` and sets
`SCITOOL_REASON_BIN`; without upstreams the e2e tests fail rather than skip.

CI exercises JSON-RPC initialization, list/call, 13-project catalog,
input validation, fail-closed audit defaults, upstream failures, and fake-CLI
transport. The fake executable tests validate the **integration plumbing**;
actual upstream numerical correctness remains the responsibility of each
repository's own tests and a future cross-package integration suite.

The availability-report unit test (`tests/test_availability_report.py`) is
**hermetic**: it regenerates the report inside a fixed synthetic environment
where nothing upstream is installed — an empty `PATH` and working directory,
every `SCITOOL_*` variable removed and each executable override pointed at a
nonexistent sentinel program (this also neutralises the module-server
`sys.executable` default), `PYTHONPATH` cleared, and the report's package
metadata handle stubbed so no distribution looks registered. Real upstream
CLIs present on the host — or overrides exported by CI — therefore cannot
change the outcome: all ten upstream records must be unverified KNOWN GAPs
and all nine fail-closed checks must still refuse in-process with their
documented markers. No upstream subprocess or network call is reached.
Capturing *real-machine* availability remains the job of
`scripts/availability_report.py` and of `tests/e2e`, which deliberately drive
the installed tools. The committed `tests/e2e/results/availability.json` is a
pre-0.5.0 snapshot captured on 2026-10-20, so it records gateway version 0.4.0
and 14 tools rather than the 0.5.1 inventory.

## Independent integration evidence

Three CI suites provide progressively stronger, but limited, verification:

1. [Protocol/unit tests](https://github.com/Furox-Art/scientific-toolkit/actions/workflows/tests.yml)
   check stdio and authenticated HTTP handling, argument validation, safe defaults,
   and fail-closed errors. Fake CLI tests are plumbing tests, not scientific evidence.
2. [Upstream source smoke checks](https://github.com/Furox-Art/scientific-toolkit/actions/workflows/real-upstream.yml)
   install all ten adapter projects from GitHub source separately and invoke their real
   adapters (CLIs or MCP stdio servers) through the gateway. The Plan Auditor
   profile runs the installed CLI `--help` directly and, through the gateway,
   only checks the refusal to audit an unconfigured plan — no real adapter
   execution, and *not* successful verification of research.
   This workflow also checks the live Render `/health` route and ensures that
   unauthenticated MCP tool calls receive HTTP 401.
3. [Official SDK interoperability](https://github.com/Furox-Art/scientific-toolkit/actions/workflows/sdk-client.yml)
   starts a temporary authenticated HTTP server, connects with the official MCP
   Python client, negotiates a session, enumerates the fourteen remote-safe tools,
   and calls `toolkit_catalog`. A generated CI-only token is used.

**Deployment scope:** CI tests both isolated packages and all ten adapters installed
in one environment. The live Render `/health` route proves only that the service
answers with `status: ok` and `transport: streamable-http`, and that an anonymous
MCP call receives HTTP 401; neither check reveals the deployed version or the
installed tool set. The 0.5.1 probe expects ten upstream adapters and fourteen remote tools.
No external ChatGPT/Claude OAuth sign-in was tested. The optional OAuth
resource verifier is implemented, but a trusted authorization server
must still be connected before OAuth-based clients can log in. Never
publish or transmit the production bearer secret in GitHub or screenshots.

## Deploy the ten upstream adapter packages on Render

The currently published Render service originally installed only the MCP gateway
with `pip install -e .`. This repository now includes a separate installation
script that installs nine upstream distributions into the system environment and
the bundled Axiomize variant into an isolated package directory. To apply this to the
**existing** service, set its **Build Command** in Render to:

```sh
bash scripts/render-build.sh
```

Keep its **Start Command** unchanged:

```sh
python -m scientific_toolkit_mcp.http_server
```

Do **not** replace or reveal the existing `SCITOOL_MCP_BEARER_TOKEN`.
Rebuild/redeploy the existing free service after changing the build command.
**Reproducibility.** `scripts/render-build.sh` is not pinned the same way in both
branches. Under GitHub Actions (`GITHUB_ACTIONS=true`) it installs the nine
standalone sibling projects and the bundled reasoning package from immutable
full commit SHAs, each annotated with the release tag it resolves to; on
Render it installs the released PyPI distributions without commit pins. A
Render rebuild therefore reflects registry state at build time, while the CI
full-stack workflow is reproducible against the recorded commits.

The [full-stack installation workflow](https://github.com/Furox-Art/scientific-toolkit/actions/workflows/full-stack-install.yml)
checks nine real adapter invocations plus a fail-closed plan-auditor smoke check in one CI
environment. That does not prove all
dependencies fit the Render Free 512 MB runtime limit or that production has
installed them: inspect Render build logs and run authenticated calls separately.
If the host runs out of memory, use separate workers or a larger instance rather
than claiming all ten upstream adapters are running.

## Optional OAuth 2.1 resource-server support

The public HTTP gateway supports **opt-in verification** of RS256-signed OAuth
access tokens from an actual independently configured identity provider. It
exposes `/.well-known/oauth-protected-resource/mcp` and includes protected
resource metadata in unauthorized responses **only when configured**.

The OAuth verifier requires `pip install -e '.[oauth]'` (included in the Render
build script) and all of these private Render environment settings:

| Environment variable | Configuration |
| --- | --- |
| `SCITOOL_OAUTH_ISSUER` | Trusted provider's HTTPS issuer URI |
| `SCITOOL_OAUTH_JWKS_URI` | Provider's HTTPS public JWKS endpoint |
| `SCITOOL_OAUTH_RESOURCE_URI` | `https://scientific-toolkit.onrender.com/mcp` |
| `SCITOOL_OAUTH_REQUIRED_SCOPE` | `mcp:tools` (optional; this is the default) |

The gateway checks signature, audience, issuer, subject, expiration and scope,
and still recognizes the administrator's original bearer token. The server
does **not** issue tokens, run an OAuth consent screen or register clients.
A production identity provider must separately support proper OAuth 2.1,
PKCE, client registration/metadata and audience-bound access tokens.
An OAuth login via Claude or ChatGPT is **not yet confirmed** and must not
be advertised as active without a real IdP and app-specific authentication test.

## Python package and PyPI publishing

The gateway's Python distribution is named [`scientific-toolkit`](https://pypi.org/project/scientific-toolkit/)
at source version `0.5.1`,
with import name `scientific_toolkit_mcp`.

```sh
python -m pip install scientific-toolkit
```

Publishing the MCP gateway does not by itself verify integration with Claude
or any other hosted AI client. Claude may be used as an orchestration client
where MCP transport and authentication are properly configured; a production
Claude OAuth sign-in and end-to-end client integration have not been verified.

The token-free GitHub Actions release workflow includes tests, sdist/wheel
building, metadata validation, and an installed-wheel smoke test. See
[PyPI publishing setup](docs/pypi-publishing.md) for the exact publisher fields
and release procedure. After a successful PyPI publish, the separate
`sign-release` workflow attaches a Sigstore (cosign) bundle for the release
artifacts. The same version also publishes to npm via Trusted Publishing
(`npm-publish.yml`, stable releases only).

Installing the gateway does not install the ten upstream adapters:
use `toolkit_doctor` to distinguish available programs from missing ones.

## Related projects

Part of the Furox scientific-computing portfolio: independently versioned projects that pair agent-facing interfaces (MCP servers and Agent Skills) with deterministic, fail-closed verification.

- [scientific-computing-system](https://github.com/Furox-Art/scientific-computing-system) — zero-dependency Python numerics with run manifests.
- [scientific-computing-system-2.0](https://github.com/Furox-Art/scientific-computing-system-2.0) — NumPy/SciPy/pandas build with replayable fit records.
- [axiomize](https://github.com/Furox-Art/axiomize) — unit-checked modeling engine with SBML, CellML and Modelica export.
- [axiomize-quantum-skills-2.0](https://github.com/Furox-Art/axiomize-quantum-skills-2.0) — modeling engine plus quantum-inspired reasoning bundle.
- [quantum-reasoning-skill](https://github.com/Furox-Art/quantum-reasoning-skill) — agent skill that keeps competing hypotheses alive.
- [plan-auditor](https://github.com/Furox-Art/plan-auditor) — evidence-based completion gate for coding agents.
- [evidence-ledger-policy-gate](https://github.com/Furox-Art/evidence-ledger-policy-gate) — deterministic security decision layer with a hash-chained ledger.
- [eq-layer](https://github.com/Furox-Art/eq-layer) — interaction-policy layer that decides how an agent speaks.
- [literature-evidence-mcp](https://github.com/Furox-Art/literature-evidence-mcp) — literature MCP server with a hash-chained evidence ledger.
- [deterministic-recipe-scaffolder](https://github.com/Furox-Art/deterministic-recipe-scaffolder) — byte-deterministic project scaffolding.
- [polyglot-python](https://github.com/Furox-Art/polyglot-python) — deterministic translation of localized Python keywords.
- [polyglot-code-guard](https://github.com/Furox-Art/polyglot-code-guard) — build and test evidence verification for local projects.
- [scientific-reasoning-auditor](https://github.com/Furox-Art/scientific-reasoning-auditor) — offline Markdown manuscript reasoning audit.

## Repository and license

Project: https://github.com/Furox-Art/scientific-toolkit

The MCP gateway is licensed under **MIT License**, as recorded in the
repository root `LICENSE`. Previously published releases retain their original
licenses. The public upstream repositories retain their own
independent licenses, names and version histories. Public Render health and
anonymous access controls have been checked by CI; authorized production calls
against upstream scientific programs have not yet been confirmed.

See also [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md),
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [CHANGELOG.md](CHANGELOG.md), and
[CITATION.cff](CITATION.cff) for citation metadata.

