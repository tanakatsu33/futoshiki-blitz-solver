"""Deterministic independently checked stress cases; no third-party packages.

Run: python3 tests/benchmark.py [--examples-only]
Generated clues are irredundant and uniqueness is checked with a separate solver.
"""
import importlib.util
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT.parent / 'kitdl/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989-kit'
spec = importlib.util.spec_from_file_location('entry', ROOT / 'main.py')
entry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(entry)


def count_solutions(n, givens, edges):
    """Independent bounded enumerator: repeated binary arc filtering, no singles."""
    full = (1 << n) - 1
    arcs = []
    for a in range(n * n):
        for b in range(a + 1, n * n):
            if a // n == b // n or a % n == b % n:
                arcs.append((a, b, False))
    arcs.extend((a, b, True) for a, b in edges)

    nodes = 0

    def visit(d, limit):
        nonlocal nodes
        nodes += 1
        if nodes > 500:
            # Conservative: a budget exhaustion never certifies uniqueness.
            return 2
        changed = True
        while changed:
            changed = False
            for a, b, less in arcs:
                x, y = d[a], d[b]
                if less:
                    u = x & ((1 << (y.bit_length() - 1)) - 1)
                    v = y & ~((x & -x) * 2 - 1)
                else:
                    u = x & ~y if y.bit_count() == 1 else x
                    v = y & ~x if x.bit_count() == 1 else y
                if not u or not v:
                    return 0
                if u != x or v != y:
                    d[a], d[b] = u, v
                    changed = True
        best = min((i for i, v in enumerate(d) if v.bit_count() > 1),
                   key=lambda i: d[i].bit_count(), default=-1)
        if best < 0:
            return 1
        total = 0
        bits = d[best]
        while bits:
            bit = bits & -bits
            bits -= bit
            child = d.copy()
            child[best] = bit
            total += visit(child, limit - total)
            if total >= limit:
                return total
        return total

    return visit([1 << (v - 1) if v else full for v in givens], 2)


def make_case(rng, n, density):
    # Random row-by-row Latin construction, not just cyclic isotopes.
    cols = [set() for _ in range(n)]
    square = []
    def fill(pos):
        if pos == n * n:
            return True
        r, c = divmod(pos, n)
        choices = list(set(range(1, n + 1)) - cols[c] - set(square[r * n:]))
        rng.shuffle(choices)
        for v in choices:
            square.append(v)
            cols[c].add(v)
            if fill(pos + 1):
                return True
            cols[c].remove(v)
            square.pop()
        return False
    assert fill(0)
    edges = []
    for a in range(n * n):
        for b in (a + 1 if a % n < n - 1 else -1, a + n if a + n < n * n else -1):
            if b >= 0 and rng.random() < density:
                edges.append((a, b) if square[a] < square[b] else (b, a))
    givens = [0] * (n * n)
    positions = list(range(n * n))
    rng.shuffle(positions)
    for i in positions:
        givens[i] = square[i]
        if count_solutions(n, givens, edges) == 1:
            break
    # Remove every redundant clue, including inequalities.
    clues = [('g', i) for i in positions if givens[i]] + [('e', e) for e in edges]
    rng.shuffle(clues)
    for kind, clue in clues:
        if kind == 'g':
            v = givens[clue]
            givens[clue] = 0
            if count_solutions(n, givens, edges) != 1:
                givens[clue] = v
        else:
            edges.remove(clue)
            if count_solutions(n, givens, edges) != 1:
                edges.append(clue)
    assert count_solutions(n, givens, edges) == 1
    return n, givens, edges, square


def encode(cases):
    lines = [str(len(cases))]
    for n, givens, edges, _ in cases:
        lines.append(f'{n} {len(edges)}')
        lines.extend(' '.join(map(str, givens[r*n:(r+1)*n])) for r in range(n))
        lines.extend(f'{a//n} {a%n} {b//n} {b%n}' for a, b in edges)
    return ('\n'.join(lines) + '\n').encode()


def timed_run(data, expected, repeats=5):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        run = subprocess.run([sys.executable, '-P', '-s', str(ROOT / 'main.py')],
                             input=data, capture_output=True, check=True, timeout=1.9)
        times.append((time.perf_counter() - start) * 1000)
        assert run.stdout == expected
    return f'median={statistics.median(times):.3f} ms max={max(times):.3f} ms'


def examples():
    for p in sorted((KIT / 'examples/input').glob('*.in')):
        data = p.read_bytes()
        expected = (KIT / 'examples/reference' / (p.stem + '.out')).read_bytes()
        print(p.name, 'exact match;', timed_run(data, expected), flush=True)
        # File protocol with closed stdin, non-repository working directory.
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / p.name).write_bytes(data)
            env = dict(os.environ, MAKEFUN_INPUT_DIR=tmp, MAKEFUN_OUTPUT_DIR=tmp)
            run = subprocess.run([sys.executable, '-P', '-s', str(ROOT / 'main.py')],
                                 stdin=subprocess.DEVNULL, capture_output=True, env=env,
                                 cwd=tmp, check=True)
            assert not run.stdout
            assert (base / (p.stem + '.out')).read_bytes() == expected


def main():
    examples()
    if '--examples-only' in sys.argv:
        return
    rng = random.Random(617204)
    cases = []
    for j in range(32):
        n = 7 + j % 2
        case = make_case(rng, n, (0, .25, .55, .85)[j % 4])
        cases.append(case)
        print(f'generated {j+1}/32: N={n}, givens={sum(bool(v) for v in case[1])}, edges={len(case[2])}', flush=True)
    expected = ('\n'.join(' '.join(map(str, square[r*n:(r+1)*n]))
                         for n, _, _, square in cases for r in range(n)) + '\n').encode()
    print('32 irredundant unique stress puzzles:', timed_run(encode(cases), expected), flush=True)
    timings = []
    for j, (n, givens, edges, square) in enumerate(cases):
        start = time.perf_counter()
        for _ in range(5):
            assert entry.solve(n, givens, edges) == square
        timings.append(((time.perf_counter() - start) * 200, j))
    print('worst individual (mean ms, zero-based index):', sorted(timings, reverse=True)[:5])


if __name__ == '__main__':
    main()
