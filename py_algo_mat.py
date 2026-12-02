import numpy as np


class Dijkstra:
    def __init__(self, matrix: np.ndarray) -> None:
        self._matrix = matrix

    @staticmethod
    def _dijkstra_algo(
        matrix: np.ndarray,
        source: int
    ) -> tuple[np.ndarray, np.ndarray]:
        n = len(matrix)
        dist = np.full(n, np.inf)
        dist[source] = 0
        visited = np.zeros(n, dtype=bool)
        parent = np.full(n, -1, dtype=int)

        for _ in range(n):
            unvisited_dists = np.where(visited, np.inf, dist)
            u = int(np.argmin(unvisited_dists))

            if dist[u] == np.inf:
                break

            visited[u] = True

            new_dists = dist[u] + matrix[u]
            improved = (~visited) & (new_dists < dist)
            dist[improved] = new_dists[improved]
            parent[improved] = u

        return dist, parent
