"""Implement weighted shortest-path and alternative-route searches."""

import numpy as np


class Algo:
    """Find weighted routes through a graph represented by a matrix."""

    def __init__(
            self,
            matrix: np.ndarray,
            src: int, dst: int
            ) -> None:
        """Store the graph matrix and source and destination node IDs."""
        self._matrix = matrix
        self._src = src
        self._dst = dst

    def yen_algo(self, k: int) -> list[tuple[list[int], float]]:
        """Return up to k loopless routes ordered by total weight."""
        shortest: list[tuple[list[int], float]] = []
        candidate: list[tuple[list[int], float]] = []

        dist, parent = Algo._dijkstra_algo(self._matrix, self._src)
        if np.isinf(dist[self._dst]):
            return []
        path = Algo._get_path_from_dijkstra(
            parent, self._src, self._dst
        )

        if not path:
            return []

        shortest.append((path, dist[self._dst]))

        for _ in range(1, k):
            previous_path = shortest[-1][0]
            for spur_index in range(len(previous_path) - 1):
                spur = previous_path[spur_index]
                root_path = previous_path[:spur_index + 1]
                mask = np.zeros(self._matrix.shape, dtype=float)
                for p, _ in shortest:
                    if p[:spur_index + 1] == root_path:
                        if spur_index + 1 < len(p):
                            next_node = p[spur_index + 1]
                            mask[spur, next_node] = np.inf
                            mask[next_node, spur] = np.inf
                for node in root_path[:-1]:
                    mask[node, :] = np.inf
                    mask[:, node] = np.inf
                spur_dist, spur_parent = Algo._dijkstra_algo(
                    self._matrix, spur, mask
                )
                if np.isinf(spur_dist[self._dst]):
                    continue
                spur_path = Algo._get_path_from_dijkstra(
                    spur_parent, spur, self._dst
                )
                if not spur_path:
                    continue
                total_path = root_path[:-1] + spur_path
                root_cost = sum(
                    self._matrix[u, v]
                    for u, v in zip(root_path[:-1], root_path[1:])
                )
                total_cost = root_cost + spur_dist[self._dst]
                known_paths = {
                    tuple(p) for p, _ in shortest + candidate
                }
                if tuple(total_path) not in known_paths:
                    candidate.append((total_path, total_cost))
            if not candidate:
                break
            best_index = min(
                range(len(candidate)),
                key=lambda i: candidate[i][1]
            )
            best_path = candidate.pop(best_index)
            shortest.append(best_path)
        return shortest

    @staticmethod
    def _get_path_from_dijkstra(
            parent: np.ndarray,
            src: int, dst: int
            ) -> list[int]:
        """Reconstruct a route from Dijkstra's parent array."""
        path: list[int] = []

        node = dst
        while node != src:
            if parent[node] < 0:
                return []
            path.append(int(node))
            node = int(parent[node])

        path.append(src)
        path.reverse()
        return path

    @staticmethod
    def _dijkstra_algo(
            matrix: np.ndarray,
            source: int,
            mask: np.ndarray | None = None
            ) -> tuple[np.ndarray, np.ndarray]:
        """Compute distances and parents, optionally masking edges."""
        n = len(matrix)
        if mask is not None and len(mask) == n:
            matrix = matrix + mask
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
