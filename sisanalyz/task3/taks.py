import json

def parse_ranking(ranking):
    clusters = []
    for x in ranking:
        if isinstance(x, list):
            clusters.append(list(map(str, x)))
        else:
            clusters.append([str(x)])
    return clusters

def build_relation_matrix(clusters, objects):
    n = len(objects)
    index = {obj: i for i, obj in enumerate(objects)}
    Y = [[0] * n for _ in range(n)]

    position = {}
    for i, cl in enumerate(clusters):
        for obj in cl:
            position[obj] = i

    for i in objects:
        for j in objects:
            if position[i] > position[j] or position[i] == position[j]:
                Y[index[i]][index[j]] = 1

    return Y

def transpose(M):
    return list(map(list, zip(*M)))

def logical_and(A, B):
    return [[A[i][j] & B[i][j] for j in range(len(A))] for i in range(len(A))]

def logical_or(A, B):
    return [[A[i][j] | B[i][j] for j in range(len(A))] for i in range(len(A))]

def warshall(E):
    n = len(E)
    R = [row[:] for row in E]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                R[i][j] |= R[i][k] & R[k][j]
    return R

def main(json_a, json_b):
    A = parse_ranking(json.loads(json_a))
    B = parse_ranking(json.loads(json_b))

    objects = sorted({x for cl in A + B for x in cl}, key=lambda x: int(x))
    n = len(objects)

    YA = build_relation_matrix(A, objects)
    YB = build_relation_matrix(B, objects)

    YAT = transpose(YA)
    YBT = transpose(YB)

    P1 = logical_and(YA, YBT)
    P2 = logical_and(YAT, YB)
    P = logical_or(P1, P2)

    contradictions = set()
    for i in range(n):
        for j in range(n):
            if i != j and P[i][j] == 0:
                contradictions.add((i, j))

    C = logical_and(YA, YB)
    for i, j in contradictions:
        C[i][j] = 1
        C[j][i] = 1

    CT = transpose(C)
    E = logical_and(C, CT)
    E_star = warshall(E)

    visited = set()
    clusters = []
    for i in range(n):
        if i not in visited:
            cl = {j for j in range(n) if E_star[i][j]}
            visited |= cl
            clusters.append(sorted(objects[j] for j in cl))

    def cluster_key(cluster):
        return min(objects.index(x) for x in cluster)

    clusters.sort(key=cluster_key)

    result = []
    for cl in clusters:
        if len(cl) == 1:
            result.append(cl[0])
        else:
            result.append(cl)

    return json.dumps(result, ensure_ascii=False)

if __name__ == "__main__":
    ranking_A = '[1,[2,3],4,[5,6,7],8,9,10]'
    ranking_B = '[[1,2],[3,4,5],6,7,9,[8,10]]'

    result = main(ranking_A, ranking_B)
    print("Согласованная кластерная ранжировка:")
    print(result)
