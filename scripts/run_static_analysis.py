from __future__ import annotations

import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = PROJECT_ROOT / "reports" / "static-analysis.md"

CHECKS = [
    (
        "1. Black",
        [sys.executable, "-m", "black", "--check", "--diff", "src", "tests"],
    ),
    (
        "2. Flake8",
        [sys.executable, "-m", "flake8", "src", "--extend-ignore=CCR001"],
    ),
    (
        "3. Cognitive complexity",
        [
            sys.executable,
            "-m",
            "flake8",
            "src",
            "--select=CCR001",
            "--max-cognitive-complexity=7",
        ],
    ),
    ("4. Pyrefly", [sys.executable, "-m", "pyrefly", "check"]),
    (
        "5. Vulture",
        [sys.executable, "-m", "vulture", "src", "vulture_whitelist.py"],
    ),
    ("6. Bandit", [sys.executable, "-m", "bandit", "-r", "src"]),
    ("7. Pytest", [sys.executable, "-m", "pytest", "-q", "--junitxml=reports/pytest.xml"]),
]


def command_text(command: list[str]) -> str:
    return " ".join(command)


def append_result(
    report: list[str], title: str, command: list[str], result: subprocess.CompletedProcess[str]
) -> None:
    output = "\n".join(part for part in (result.stdout, result.stderr) if part).strip()
    report.extend(
        [
            f"## {title}",
            "",
            f"Command: `{command_text(command)}`",
            "",
            f"Exit code: **{result.returncode}**",
            "",
            "```text",
            output or "(no output)",
            "```",
            "",
        ]
    )


def main() -> int:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report = [
        "# Static analysis report",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "Checks run sequentially and stop on the first non-zero exit code.",
        "",
    ]

    final_code = 0
    for title, command in CHECKS:
        result = subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if title == "7. Pytest" and result.returncode == 0:
            suites = ET.parse(PROJECT_ROOT / "reports" / "pytest.xml").getroot()
            if any(int(suite.get("skipped", "0")) for suite in suites.iter("testsuite")):
                result = subprocess.CompletedProcess(
                    command, 1, result.stdout, result.stderr + "\nSkipped tests are not accepted in CI.\n"
                )
        append_result(report, title, command, result)
        REPORT_PATH.write_text("\n".join(report), encoding="utf-8")
        if result.returncode != 0:
            final_code = result.returncode
            break

    if final_code == 0:
        report.extend(["## Result", "", "All checks passed.", ""])
        REPORT_PATH.write_text("\n".join(report), encoding="utf-8")

    print(REPORT_PATH.read_text(encoding="utf-8"))
    return final_code


if __name__ == "__main__":
    raise SystemExit(main())
