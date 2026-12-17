"""Deterministic, event-driven Futoshiki solver; standard library only."""
import os
import sys


STRUCTURES = {}


def structure(n):
    cached = STRUCTURES.get(n)
    if cached is not None:
        return cached
    size = n * n
    full = (1 << n) - 1
    groups = [tuple(range(r * n, (r + 1) * n)) for r in range(n)]
    groups += [tuple(range(c, size, n)) for c in range(n)]
    peers = [tuple(j for j in groups[i // n] + groups[n + i % n]
                   if j != i) for i in range(size)]
    units = [(1 << (i // n)) | (1 << (n + i % n)) for i in range(size)]
    # Allowed values on the smaller/larger end of an inequality.
    below = [0] + [(1 << (m.bit_length() - 1)) - 1 for m in range(1, full + 1)]
    above = [0] + [full & -(2 * (m & -m)) for m in range(1, full + 1)]
    counts = [m.bit_count() for m in range(full + 1)]
    cached = groups, peers, units, below, above, counts
    STRUCTURES[n] = cached
    return cached


def solve(n, givens, edges):
    full = (1 << n) - 1
    size = n * n
    groups, peers, units, below, above, counts = structure(n)
    smaller = [[] for _ in range(size)]
    larger = [[] for _ in range(size)]
    for a, b in edges:
        larger[a].append(b)
        smaller[b].append(a)
    domains = [1 << (v - 1) if v else full for v in givens]

    def search(d, queue, dirty):
        # Only changed cells propagate. Parent states are already fixed points.
        seen = [0] * size
        while True:
            while queue:
                i = queue.pop()
                mask = d[i]
                if seen[i] == mask:
                    continue
                seen[i] = mask
                if not mask & (mask - 1):
                    keep = full ^ mask
                    for j in peers[i]:
                        old = d[j]
                        new = old & keep
                        if new != old:
                            if not new:
                                return None
                            d[j] = new
                            queue.append(j)
                            dirty |= units[j]
                keep = below[mask]
                for j in smaller[i]:
                    old = d[j]
                    new = old & keep
                    if new != old:
                        if not new:
                            return None
                        d[j] = new
                        queue.append(j)
                        dirty |= units[j]
                keep = above[mask]
                for j in larger[i]:
                    old = d[j]
                    new = old & keep
                    if new != old:
                        if not new:
                            return None
                        d[j] = new
                        queue.append(j)
                        dirty |= units[j]
            if not dirty:
                break
            # A unit is revisited only after one of its domains changes.
            bit = dirty & -dirty
            dirty ^= bit
            group = groups[bit.bit_length() - 1]
            once = twice = 0
            for i in group:
                mask = d[i]
                twice |= once & mask
                once |= mask
            if once != full:
                return None
            singles = once & ~twice
            if singles:
                for i in group:
                    mask = d[i]
                    unique = mask & singles
                    if unique:
                        if unique & (unique - 1):
                            return None
                        if mask != unique:
                            d[i] = unique
                            queue.append(i)
                            dirty |= units[i]
        best = -1
        best_count = n + 1
        for i, mask in enumerate(d):
            count = counts[mask]
            if 1 < count < best_count:
                best = i
                best_count = count
                if count == 2:
                    break
        if best < 0:
            return d
        choices = d[best]
        while choices:
            bit = choices & -choices
            choices ^= bit
            child = d.copy()
            child[best] = bit
            result = search(child, [best], units[best])
            if result is not None:
                return result
        return None

    answer = search(domains, list(range(size)), (1 << (2 * n)) - 1)
    if answer is None:
        raise ValueError('Unsolvable puzzle')
    return [mask.bit_length() for mask in answer]


def solve_batch(data):
    values = iter(map(int, data.split()))
    lines = []
    for _ in range(next(values)):
        n, k = next(values), next(values)
        givens = [next(values) for _ in range(n * n)]
        edges = []
        for _ in range(k):
            a = next(values) * n + next(values)
            b = next(values) * n + next(values)
            edges.append((a, b))
        answer = solve(n, givens, edges)
        for r in range(n):
            lines.append(' '.join(map(str, answer[r * n:(r + 1) * n])))
    return '\n'.join(lines) + '\n'


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    files = sorted(name for name in os.listdir(input_dir) if name.endswith('.in')) if os.path.isdir(input_dir) else []
    if files:
        os.makedirs(output_dir, exist_ok=True)
        for name in files:
            with open(os.path.join(input_dir, name), 'rb') as source:
                result = solve_batch(source.read())
            with open(os.path.join(output_dir, name[:-3] + '.out'), 'w') as target:
                target.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.write(solve_batch(data))


if __name__ == '__main__':
    main()
