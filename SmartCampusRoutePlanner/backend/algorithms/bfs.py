"""
Breadth-First Search (BFS) Module
Implements unweighted shortest path algorithm

Time Complexity: O(V + E)
Space Complexity: O(V)

Use when all pathways have equal importance (not optimal for weighted graphs)
"""

from typing import Dict, List, Tuple
from collections import deque
from .graph import CampusGraph


class BFSRoutePlanner:
    """
    BFS shortest path algorithm (unweighted)
    
    Note: For campus navigation with distance weights, use Dijkstra instead
    BFS is useful for minimum-hop routes (fewest intermediate buildings)
    """
    
    def __init__(self, graph: CampusGraph):
        self.graph = graph
    
    def find_shortest_path(self, source_id: int, dest_id: int) -> Tuple[int, List[int]]:
        """
        Find minimum-hop path (ignores edge weights)
        
        Returns:
            Tuple of (num_hops, path_as_list_of_building_ids)
        
        Time Complexity: O(V + E)
        Space Complexity: O(V)
        """
        visited = {source_id}
        queue = deque([(source_id, [source_id])])
        
        while queue:
            current_id, path = queue.popleft()
            
            if current_id == dest_id:
                return len(path) - 1, path  # Return number of hops
            
            for edge in self.graph.get_neighbors(current_id):
                neighbor_id = edge.destination.id
                
                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    queue.append((neighbor_id, path + [neighbor_id]))
        
        return -1, []  # No path found


def bfs_shortest_path(graph: CampusGraph, source: int, dest: int) -> Tuple[int, List[int]]:
    """Convenience function for BFS"""
    planner = BFSRoutePlanner(graph)
    return planner.find_shortest_path(source, dest)
