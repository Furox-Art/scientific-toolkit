"""Fail-closed integrity gate for the full toolkit and upstream adapter suites."""

from __future__ import annotations

import pytest

_skipped_reports: list[pytest.TestReport] = []


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    """Count skips ourselves; the gate must not depend on a reporter plugin."""
    if report.skipped:
        _skipped_reports.append(report)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Any skip is a provisioning or test gap, not a green release."""
    reporter = session.config.pluginmanager.get_plugin("terminalreporter")
    skipped = len(_skipped_reports)
    if reporter is not None:
        skipped = max(skipped, len(reporter.stats.get("skipped", ())))
    if skipped:
        if reporter is not None:
            reporter.write_sep(
                "!", f"QUALITY GATE FAILED: {skipped} skipped test(s)")
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
