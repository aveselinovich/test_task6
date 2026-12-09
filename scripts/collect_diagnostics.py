"""Collect actual diagnostic output without weakening the mandatory CI gate."""
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable


def collect(lines, title, args, cwd, finding_codes):
    result = subprocess.run(
        [PYTHON, '-m', *args], cwd=cwd, capture_output=True, text=True
    )
    lines.extend([
        f'## {title}', '', f'Command: `python -m {" ".join(args)}`', '',
        f'Exit code: **{result.returncode}**', '', '```text',
        result.stdout + result.stderr or '(no output)', '```', '',
    ])
    if result.returncode not in finding_codes:
        lines.append('Unexpected tool failure; inspect the output above.')
        return False
    return True


def main():
    report = ['# Additional diagnostics: original and corrected code', '',
              'Nonzero finding codes here are recorded, not treated as passing checks. '
              'The mandatory seven checks run separately and must all pass.', '']
    ok = True
    with tempfile.TemporaryDirectory() as temp:
        with zipfile.ZipFile(ROOT / 'baseline' / 'original-source.zip') as archive:
            archive.extractall(temp)
        # Use the same tools and thresholds as the corrected project. The original
        # syntax error may prevent some analyzers from examining all functions.
        for title, args, codes in [
            ('Black', ['black', '--check', '--diff', 'src', 'tests'], {0, 1, 123}),
            ('Flake8', ['flake8', 'src', '--extend-ignore=CCR001'], {0, 1}),
            ('Cognitive complexity', ['flake8', 'src', '--select=CCR001', '--max-cognitive-complexity=7'], {0, 1}),
            ('Pyrefly', ['pyrefly', 'check'], {0, 1}),
            ('Vulture', ['vulture', 'src'], {0, 1, 2, 3}),
            ('Bandit', ['bandit', '-r', 'src'], {0, 1}),
            ('Pytest collection', ['pytest', '--collect-only', '-q'], {0, 2}),
        ]:
            ok = collect(report, 'Before: ' + title, args, temp, codes) and ok
    # No confidence filter or severity filter for these additional scans.
    for title, args, codes in [
        ('After: Vulture tests only', ['vulture', 'tests', '--min-confidence', '60'], {0, 3}),
        ('After: Vulture src and tests', ['vulture', 'src', 'tests', 'vulture_whitelist.py', '--min-confidence', '60'], {0, 3}),
        ('After: Bandit tests', ['bandit', '-r', 'tests'], {0, 1}),
    ]:
        ok = collect(report, title, args, ROOT, codes) and ok
    report.extend(['## Interpretation', '', 'See ANALYTICAL_REPORT.md for explanations of '
                   'pytest discovery, fixtures, mocks and Bandit test-only findings. '
                   'Any new or unexpected finding requires review; this report does not certify it as a false positive.', ''])
    path = ROOT / 'reports' / 'additional-diagnostics.md'
    path.parent.mkdir(exist_ok=True)
    path.write_text('\n'.join(report), encoding='utf-8')
    print(path.read_text(encoding='utf-8'))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
