from typing import List, Tuple
from collections import defaultdict, deque

def main(s: str, e: str) -> Tuple[
    List[List[bool]],
    List[List[bool]],
    List[List[bool]],
    List[List[bool]],
    List[List[bool]],
]:
    edges = []
    nodes = set()

    for line in s.strip().splitlines():
        u, v = map(int, line.split(","))
        edges.append((u, v))
        nodes.add(u)
        nodes.add(v)

    root = int(e)
    nodes.add(root)

    nodes = sorted(nodes)
    idx = {v: i for i, v in enumerate(nodes)}
    n = len(nodes)

    children = defaultdict(list)
    parent = {}

    for u, v in edges:
        children[u].append(v)
        parent[v] = u

    ancestors = defaultdict(set)
    descendants = defaultdict(set)

    q = deque([root])
    order = []

    while q:
        u = q.popleft()
        order.append(u)
        for v in children[u]:
            ancestors[v].add(u)
            ancestors[v].update(ancestors[u])
            q.append(v)

    for u in reversed(order):
        for v in children[u]:
            descendants[u].add(v)
            descendants[u].update(descendants[v])

    def empty():
        return [[False] * n for _ in range(n)]

    r1 = empty()
    r2 = empty()
    r3 = empty()
    r4 = empty()
    r5 = empty()

    for u, v in edges:
        r1[idx[u]][idx[v]] = True
        r2[idx[v]][idx[u]] = True

    for u in nodes:
        for v in descendants[u]:
            if parent.get(v) != u:
                r3[idx[u]][idx[v]] = True

    for v in nodes:
        for u in ancestors[v]:
            if parent.get(v) != u:
                r4[idx[v]][idx[u]] = True

    siblings = defaultdict(list)
    for v, p in parent.items():
        siblings[p].append(v)

    for group in siblings.values():
        for i in group:
            for j in group:
                if i != j:
                    r5[idx[i]][idx[j]] = True

    return r1, r2, r3, r4, r5


def print_matrix(name, m, nodes):
    print(f"\n{name}")
    print("   ", *nodes)
    for i, row in enumerate(m):
        print(f"{nodes[i]:2} ", *[int(x) for x in row])


if __name__ == "__main__":
    print("Введите рёбра графа (u,v), по одному в строке.")
    print("Пустая строка — конец ввода:\n")

    lines = []
    while True:
        line = input()
        if not line.strip():
            break
        lines.append(line)

    s = "\n".join(lines)
    e = input("Введите корень: ")

    r1, r2, r3, r4, r5 = main(s, e)

    nodes = sorted(
        {int(x) for line in lines for x in line.split(",")} | {int(e)}
    )

    print_matrix("r1 — непосредственное управление", r1, nodes)
    print_matrix("r2 — непосредственное подчинение", r2, nodes)
    print_matrix("r3 — опосредованное управление", r3, nodes)
    print_matrix("r4 — опосредованное подчинение", r4, nodes)
    print_matrix("r5 — соподчинение", r5, nodes)
