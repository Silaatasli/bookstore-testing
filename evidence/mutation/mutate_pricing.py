"""Mutation experiment for bookstore/pricing.py.

Same procedure as mutate_orders.py: each mutant changes exactly one
expression. The project is copied to a temporary directory, the mutant is
applied to the copy, and pytest is run against the starter suite and the
expanded suite. The working tree is never modified, so no mutant can be
committed by accident.

Usage (from the project root):
    python evidence/mutation/mutate_pricing.py

Outputs (in evidence/mutation/):
    pricing-mutants.md       result table
    pricing-mutants-raw.txt  full pytest output for every run
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TARGET = 'bookstore/pricing.py'
TIMEOUT = 60

SUITES = {
    'starter': ['tests/test_starter.py'],
    'expanded': ['tests'],
}

# (id, operator type, line, original text, mutated text)
# The original text must occur exactly once in the file, so some entries
# include surrounding context. The table shows the first line only.
MUTANTS = [
    ('M-P1', 'Relational', 2,
     'def discount_rate(subtotal, premium, coupon):\n    if subtotal < 0:',
     'def discount_rate(subtotal, premium, coupon):\n    if subtotal <= 0:'),
    ('M-P2', 'Relational', 4,
     'if premium and subtotal >= 10000:', 'if premium and subtotal > 10000:'),
    ('M-P3', 'Constant', 4,
     'if premium and subtotal >= 10000:', 'if premium and subtotal >= 9999:'),
    ('M-P4', 'Boolean', 4,
     'if premium and subtotal >= 10000:', 'if premium or subtotal >= 10000:'),
    ('M-P5', 'Constant', 5,
     'return 15\n', 'return 14\n'),
    ('M-P6', 'Boolean', 8,
     'if coupon:', 'if not coupon:'),
    ('M-P7', 'Relational', 14,
     'def shipping_fee(subtotal, premium, express):\n    if subtotal < 0:',
     'def shipping_fee(subtotal, premium, express):\n    if subtotal <= 0:'),
    ('M-P8', 'Relational', 16,
     'if subtotal >= 15000:', 'if subtotal > 15000:'),
    ('M-P9', 'Constant', 21,
     'return 1500', 'return 1000'),
    ('M-P10', 'Arithmetic', 26,
     '// 100', '/ 100'),
    ('M-P11', 'Arithmetic', 27,
     'return subtotal - discount +', 'return subtotal + discount +'),
    ('M-P12', 'Arithmetic', 27,
     '+ shipping_fee(subtotal, premium, express)',
     '+ shipping_fee(subtotal - discount, premium, express)'),
    ('M-P13', 'Relational', 2,
     'def discount_rate(subtotal, premium, coupon):\n    if subtotal < 0:',
     'def discount_rate(subtotal, premium, coupon):\n    if subtotal <= -1:'),
]

# Mutants expected to be equivalent, with the justification. A mutant listed
# here is classified as equivalent only if it actually survives the expanded
# suite; if any test kills it, it is reported as killed (not equivalent).
EQUIVALENT = {
    'M-P13': 'Subtotals are integer cents (brief, Section 4), and for every integer x, '
             '`x < 0` and `x <= -1` have the same truth value, so no valid input can '
             'distinguish the mutant from the original.',
}


def run_suite(workdir, paths):
    cmd = [sys.executable, '-m', 'pytest', '-q', '-rf', '-p', 'no:cacheprovider',
           *paths]
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    try:
        proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True,
                              encoding='utf-8', errors='replace', env=env,
                              timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return 'timeout', [], 'TIMEOUT'
    out = proc.stdout + proc.stderr
    failed = re.findall(r'^FAILED (\S+)', out, re.M)
    if proc.returncode == 0:
        return 'survived', failed, out
    if proc.returncode == 1:
        return 'killed', failed, out
    return 'invalid', failed, out


def mutated_line(old, new):
    """Return the line that actually changes (the table shows this line)."""
    for a, b in zip(old.splitlines(), new.splitlines()):
        if a != b:
            return a.strip(), b.strip()
    return old.strip(), new.strip()


def main():
    original = (ROOT / TARGET).read_text(encoding='utf-8')
    rows = []
    raw = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / 'project'
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(
            '.git', '.venv', '.pytest_cache', '__pycache__', 'evidence', 'docs',
            '.coverage', 'coverage.xml'))

        for name, paths in SUITES.items():
            status, failed, out = run_suite(work, paths)
            raw.append(f'===== ORIGINAL (no mutant) / {name} suite =====\n{out}')
            if status != 'survived':
                sys.exit(f'{name} suite does not pass on unmutated code; stop.')

        for mid, op, line, old, new in MUTANTS:
            assert original.count(old) == 1, f'{mid}: original text not unique'
            (work / TARGET).write_text(original.replace(old, new), encoding='utf-8',
                                       newline='\n')
            result = {}
            for name, paths in SUITES.items():
                status, failed, out = run_suite(work, paths)
                result[name] = (status, failed)
                a, b = mutated_line(old, new)
                raw.append(f'===== {mid} / {name} suite =====\n'
                           f'{TARGET}:{line}: {a!r} -> {b!r}\n'
                           f'{out}')
            (work / TARGET).write_text(original, encoding='utf-8', newline='\n')
            rows.append((mid, op, line, old, new, result))

    lines = [
        '# Mutation results: bookstore/pricing.py',
        '',
        'Generated by `python evidence/mutation/mutate_pricing.py` on the fixed code '
        '(all tests passing). One change per mutant.',
        '',
        '| ID | Operator type | Line | Original | Mutant | Starter suite | Expanded suite | Killing tests (expanded) |',
        '|---|---|---|---|---|---|---|---|',
    ]
    counts = {name: {'killed': 0, 'survived': 0, 'equivalent': 0, 'invalid': 0,
                     'timeout': 0}
              for name in SUITES}
    equivalent_found = []
    for mid, op, line, old, new, result in rows:
        # A listed mutant is equivalent only if the expanded suite cannot kill it.
        is_equivalent = mid in EQUIVALENT and result['expanded'][0] == 'survived'
        if is_equivalent:
            equivalent_found.append(mid)
        shown = {}
        for name in SUITES:
            status = result[name][0]
            if is_equivalent and status == 'survived':
                status = 'equivalent'
            counts[name][status] += 1
            shown[name] = status if status != 'equivalent' else 'survived (equivalent)'
        killers = result['expanded'][1]
        killer_text = '<br>'.join(f'`{k.split("::", 1)[1]}`' for k in killers[:4])
        if len(killers) > 4:
            killer_text += f'<br>(+{len(killers) - 4} more, see raw log)'
        a, b = mutated_line(old, new)
        lines.append(
            f'| {mid} | {op} | {line} | `{a}` | `{b}` | '
            f'{shown["starter"]} | {shown["expanded"]} | {killer_text or "-"} |')
    survivors = counts['expanded']['survived']
    lines += [
        '',
        'Mutation score = killed / (killed + non-equivalent survived) x 100. '
        'Equivalent, invalid and timeout mutants are excluded and counted separately.',
        'No survivor is assumed equivalent; any non-equivalent survivor of the expanded suite is analysed in '
        'docs/mutation.md.' if survivors else 'The expanded suite has no non-equivalent survivors.',
        '',
    ]
    for mid in equivalent_found:
        lines.append(f'Equivalent mutant {mid}: {EQUIVALENT[mid]}')
        lines.append('')
    lines += [
        '| Suite | Killed | Survived (non-equivalent) | Equivalent | Invalid | Timeout | Mutation score |',
        '|---|---|---|---|---|---|---|',
    ]
    for name in SUITES:
        c = counts[name]
        denom = c['killed'] + c['survived']
        score = f'{c["killed"]}/{denom} = {c["killed"] / denom:.1%}' if denom else 'n/a'
        lines.append(f'| {name} | {c["killed"]} | {c["survived"]} | {c["equivalent"]} | '
                     f'{c["invalid"]} | {c["timeout"]} | {score} |')
    lines.append('')
    (OUT / 'pricing-mutants.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    (OUT / 'pricing-mutants-raw.txt').write_text('\n'.join(raw), encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
