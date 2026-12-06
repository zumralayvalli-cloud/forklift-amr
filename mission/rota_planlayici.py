
import heapq
import math
from duraklar import durak_yukle


duraklar = durak_yukle()


def mesafe(a, b):
    return math.hypot(
        duraklar[a].x - duraklar[b].x,
        duraklar[a].y - duraklar[b].y
    )


graph = {
    "START": {},
    "A1": {},
    "A2": {},
    "A3": {},
    "KAPI1": {},
    "KAPI2": {},
    "B1": {},
    "B2": {},
    "B3": {}
}


def bagla(a, b):
    uzaklik = mesafe(a, b)
    graph[a][b] = uzaklik
    graph[b][a] = uzaklik


# Alma bölgesi
for nokta in ["A1", "A2", "A3"]:
    bagla("START", nokta)
    bagla(nokta, "KAPI1")

# Kontrollü kapı
bagla("KAPI1", "KAPI2")

# Bırakma bölgesi
for nokta in ["B1", "B2", "B3"]:
    bagla("KAPI2", nokta)


def shortest_path(start, goal):

    if start not in graph or goal not in graph:
        return None, []

    queue = [(0, start, [start])]
    visited = set()

    while queue:
        distance, node, path = heapq.heappop(queue)

        if node in visited:
            continue

        visited.add(node)

        if node == goal:
            return distance, path

        for neighbor, weight in graph[node].items():
            if neighbor not in visited:
                heapq.heappush(
                    queue,
                    (distance + weight, neighbor,
                     path + [neighbor])
                )

    return None, []


if __name__ == "__main__":
    distance, path = shortest_path("A2", "B3")

    print("Rota:", " -> ".join(path))
    print("Tahmini mesafe:", round(distance, 2))
