import json

def membership(x, points):
    if x <= points[0][0]:
        return points[0][1]
    if x >= points[-1][0]:
        return points[-1][1]
    for i in range(len(points) - 1):
        x1, m1 = points[i]
        x2, m2 = points[i + 1]
        if x1 <= x <= x2:
            if x2 == x1:
                return max(m1, m2)
            return m1 + (m2 - m1) * (x - x1) / (x2 - x1)
    return 0.0

def main(temp_json, heat_json, rules_json, current_temp):
    temp_data = json.loads(temp_json)
    heat_data = json.loads(heat_json)
    rules = json.loads(rules_json)

    temp_terms = temp_data.get("температура", [])
    heat_terms = heat_data.get("температура", [])

    activations = {}
    for term in temp_terms:
        activations[term["id"]] = membership(current_temp, term["points"])

    s_min = min(p[0] for ht in heat_terms for p in ht["points"])
    s_max = max(p[0] for ht in heat_terms for p in ht["points"])
    steps = 200
    ds = (s_max - s_min) / steps if s_max != s_min else 1

    clipped = {ht["id"]: [] for ht in heat_terms}

    for in_tid, out_hid in rules:
        a = activations.get(in_tid, 0.0)
        for ht in heat_terms:
            if ht["id"] == out_hid:
                curve = []
                for i in range(steps + 1):
                    s = s_min + i * ds
                    curve.append([s, min(a, membership(s, ht["points"]))])
                clipped[out_hid].append(curve)

    aggregated = []
    for i in range(steps + 1):
        s = s_min + i * ds
        mu = max(c[i][1] for curves in clipped.values() for c in curves) if any(clipped.values()) else 0
        aggregated.append([s, mu])

    max_mu = max(m[1] for m in aggregated)
    for s, mu in aggregated:
        if mu == max_mu:
            return float(s)
    return 0.0


if __name__ == "__main__":
    temp_json = '''
    {
      "температура": [
          {
          "id": "холодно",
          "points": [[0,1],[18,1],[22,0],[50,0]]
          },
          {
          "id": "комфортно",
          "points": [[18,0],[22,1],[24,1],[26,0]]
          },
          {
          "id": "жарко",
          "points": [[0,0],[24,0],[26,1],[50,1]]
          }
      ]
    }
    '''

    heat_json = '''
    {
      "температура": [
          {
            "id": "слабый",
            "points": [[0,0],[0,1],[5,1],[8,0]]
          },
          {
            "id": "умеренный",
            "points": [[5,0],[8,1],[13,1],[16,0]]
          },
          {
            "id": "интенсивный",
            "points": [[13,0],[18,1],[23,1],[26,0]]
          }
      ]
    }
    '''

    rules_json = '''
    [
        ["холодно", "интенсивный"],
        ["комфортно", "умеренный"],
        ["жарко", "слабый"]
    ]
    '''

    current_temp = 24.0

    result = main(temp_json, heat_json, rules_json, current_temp)
    print(result)
