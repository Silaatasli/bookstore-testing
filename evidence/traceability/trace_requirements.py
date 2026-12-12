"""Build the requirement-to-test mapping from the collected test suite.

Every test is tagged with requirement IDs in its name, its parametrize id or
its docstring (for example `R1-REQ-P2-P4` or a docstring starting with `REQ-O3, REQ-O5`). The two
starter tests have no tags, so their requirements are listed in STARTER.

Usage (from the project root):
    python evidence/traceability/trace_requirements.py

Output: evidence/traceability/requirements-to-tests.txt
"""
import collections
import importlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / 'requirements-to-tests.txt'
STARTER = {'test_standard_shipping': ['REQ-P6'], 'test_order_reduces_stock': ['REQ-O7']}
ORDER = ([f'REQ-P{i}' for i in range(1, 10)] + [f'REQ-O{i}' for i in range(1, 10)]
         + [f'REQ-L{i}' for i in range(1, 6)])


def tags(text):
    """Find REQ IDs, including the short form REQ-P2-P4 (= REQ-P2 and REQ-P4)."""
    text = text.replace('_', '-').upper()
    found = set()
    for m in re.finditer(r'REQ-([POL])(\d)((?:-[POL]?\d)*)', text):
        prefix = m.group(1)
        found.add(f'REQ-{prefix}{m.group(2)}')
        for extra_prefix, digit in re.findall(r'-([POL]?)(\d)', m.group(3)):
            found.add(f'REQ-{extra_prefix or prefix}{digit}')
    return found


def main():
    proc = subprocess.run([sys.executable, '-m', 'pytest', '--collect-only', '-q',
                           '-p', 'no:cacheprovider'], cwd=ROOT, capture_output=True, text=True)
    nodes = [line for line in proc.stdout.splitlines() if '::' in line]
    sys.path.insert(0, str(ROOT))
    mapping = collections.defaultdict(lambda: collections.defaultdict(int))
    untagged = []
    for node in nodes:
        path, rest = node.split('::', 1)
        func = rest.split('[')[0]
        param_id = rest[len(func):]
        module = importlib.import_module(path[:-3].replace('/', '.'))
        doc = getattr(module, func).__doc__ or ''
        found = tags(func) | tags(param_id) | tags(doc) | set(STARTER.get(func, []))
        if not found:
            untagged.append(node)
        for req in found:
            mapping[req][f'{Path(path).name}::{func}'] += 1

    lines = [f'Collected tests: {len(nodes)}', f'Tests without a requirement: {len(untagged)}']
    lines += [f'  {n}' for n in untagged]
    missing = [r for r in ORDER if r not in mapping]
    lines.append(f'Requirements without a test: {len(missing)} {missing}')
    lines.append('')
    for req in ORDER:
        tests = mapping.get(req, {})
        lines.append(f'{req}: {sum(tests.values())} test cases')
        for name, count in tests.items():
            lines.append(f'  {name} ({count})')
    OUT.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
