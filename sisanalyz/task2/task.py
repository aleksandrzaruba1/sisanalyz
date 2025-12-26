from typing import Tuple
from collections import defaultdict, deque
import math

def main(s: str, e: str) -> Tuple[float, float]:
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

    n = len(nodes)
    k = 5  # число отношений

    # Граф
    children = defaultdict(list)
    parent = {}

    for u, v in edges:
        children[u].append(v)
        parent[v] = u

    # Предки и потомки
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

    l = {node: [0] * 5 for node in nodes}

    # r1
    for u, v in edges:
        l[u][0] += 1

    # r2
    for v in parent:
        l[v][1] += 1

    # r3
    for u in nodes:
        for v in descendants[u]:
            if parent.get(v) != u:
                l[u][2] += 1

    # r4
    for v in nodes:
        for u in ancestors[v]:
            if parent.get(v) != u:
                l[v][3] += 1

    # r5
    siblings = defaultdict(list)
    for v, p in parent.items():
        siblings[p].append(v)

    for group in siblings.values():
        for v in group:
            l[v][4] += len(group) - 1

    # Энтропия
    H = 0.0
    denom = n - 1

    for node in nodes:
        for i in range(5):
            p = l[node][i] / denom
            if p > 0:
                H -= p * math.log2(p)

    # Нормализация
    c = 1 / (math.e * math.log(2))
    H_ref = c * n * k
    h = H / H_ref

    return round(H, 1), round(h, 1)


if __name__ == "__main__":
    print("Введите рёбра графа в формате u,v (по одному в строке).")
    print("Пустая строка — конец ввода.\n")

    lines = []
    while True:
        line = input()
        if not line.strip():
            break
        lines.append(line)

    s = "\n".join(lines)
    e = input("Введите идентификатор корневого узла: ")

    H, h = main(s, e)

    print("\nРезультат:")
    print(f"Энтропия структуры графа H(M, R) = {H}")
    print(f"Нормированная структурная сложность h(M, R) = {h}")
