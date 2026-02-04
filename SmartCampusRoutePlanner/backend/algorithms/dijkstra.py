"""
================================================================================
DIJKSTRA'S ALGORITHM: Shortest Path in Weighted Graphs
================================================================================

This module implements Dijkstra's shortest path algorithm for finding the
optimal route between two campus buildings.

ALGORITHM OVERVIEW:
───────────────────
Dijkstra's is a GREEDY algorithm that finds the single-source shortest path
to all reachable vertices in a weighted graph with NON-NEGATIVE weights.

Key Properties:
    - Greedy Choice: Always expand the closest unvisited vertex
    - Optimal Substructure: Shortest path contains shortest subpaths
    - Non-negative Weights: Essential requirement (campus distances always ≥ 0)
    - Single-Source: Computes paths from one source to all others

WHY DIJKSTRA FOR CAMPUS NAVIGATION?
────────────────────────────────────
✓ Non-negative weights (distances/times always positive)
✓ Single-source queries ("From CSE to anywhere")
✓ Sparse graph (150 edges vs 2,500 possible)
✓ Time complexity O((V+E) log V) = ~1,120 operations for 50-building campus
✓ Priority queue support makes it efficient
✓ Real-time congestion updates via dynamic weights

TIME COMPLEXITY: O((V + E) log V)
──────────────────────────────────
    V × heappop (extraction):     O(V log V)
    E × heappush (relaxation):    O(E log V)
    Total:                         O((V + E) log V)

For RVCE Campus (V=50, E=150):
    O((50 + 150) × log 50) = O(200 × 5.6) ≈ 1,120 operations
    Execution Time: < 1 millisecond on modern CPU ✓

SPACE COMPLEXITY: O(V)
──────────────────────
    distance array:     O(V)
    parent array:       O(V)
    visited set:        O(V)
    priority queue:     O(V) worst case
    Total:              O(V)

For 50 buildings: ~400 bytes per array

ALGORITHM STEPS:
────────────────
1. Initialize distances (all ∞ except source = 0)
2. Add source to priority queue
3. While priority queue not empty:
   a. Extract vertex with minimum distance
   b. If already visited, skip (optimization)
   c. Mark as visited
   d. For each neighbor:
      - Calculate distance through current vertex
      - If shorter path found, update and add to queue
4. Return shortest distance and reconstruct path

================================================================================
"""

import heapq
import time
from typing import Dict, List, Tuple, Optional, Set

try:
    from .graph import CampusGraph
except ImportError:
    from graph import CampusGraph


class DijkstraRoutePlanner:
    """
    Implements Dijkstra's shortest path algorithm for campus navigation
    
    This class handles finding optimal routes between campus buildings,
    accounting for real-time traffic conditions (congestion levels).
    
    Attributes:
        graph (CampusGraph): The campus graph to search
        distance (Dict): Shortest known distance to each vertex
        parent (Dict): Parent node in shortest path tree
        visited (Set): Vertices already processed
    """
    
    def __init__(self, graph: CampusGraph):
        """
        Initialize the route planner with a campus graph
        
        Args:
            graph: CampusGraph instance representing the campus
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        self.graph = graph
        self.distance = {}
        self.parent = {}
        self.visited = set()
        self.exploration_order = []  # Track the order nodes are explored
    
    def find_shortest_path(self, source_id: int, dest_id: int) -> Tuple[float, List[int], int, List[int]]:
        """
        Find shortest path from source building to destination building
        
        This is the main entry point for finding optimal routes between
        any two campus locations.
        
        Args:
            source_id: ID of starting building
            dest_id: ID of destination building
        
        Returns:
            Tuple of (shortest_distance_in_meters, path_as_list_of_building_ids, nodes_explored_count, exploration_order)
            Returns (inf, [], 0, []) if no path exists
        
        Raises:
            ValueError: If source or destination building doesn't exist
        
        Example:
            >>> distance, path = planner.find_shortest_path(1, 7)
            >>> print(f"Shortest distance: {distance}m")
            >>> print(f"Route: {' → '.join([buildings[id] for id in path])}")
        
        TIME COMPLEXITY: O((V + E) log V)
        ─────────────────────────────────
        SPACE COMPLEXITY: O(V)
        """
        # Validate inputs
        if source_id not in self.graph.buildings:
            raise ValueError(f"Source building {source_id} not found")
        if dest_id not in self.graph.buildings:
            raise ValueError(f"Destination building {dest_id} not found")
        
        # Optimization: source == destination
        if source_id == dest_id:
            return 0.0, [source_id], 1, [source_id]
        
        # =====================================================================
        # STEP 1: INITIALIZATION
        # =====================================================================
        # Initialize all distances to infinity (unreachable)
        self.distance = {building_id: float('inf') 
                        for building_id in self.graph.buildings}
        self.distance[source_id] = 0  # Source has distance 0
        
        # Initialize parent pointers (for path reconstruction)
        self.parent = {building_id: None 
                      for building_id in self.graph.buildings}
        
        # Track visited vertices (greedy pruning)
        self.visited = set()
        self.exploration_order = []  # Track exploration order
        
        # Priority queue: heap of (distance, building_id) tuples
        # Min-heap automatically gives us the closest unvisited vertex
        pq = [(0, source_id)]
        
        # =====================================================================
        # STEP 2: MAIN ALGORITHM LOOP
        # =====================================================================
        while pq:
            # Extract vertex with minimum distance (GREEDY CHOICE)
            # Time: O(log V)
            current_dist, current_id = heapq.heappop(pq)
            
            # Skip if already visited
            # (Can be multiple entries in heap for same vertex)
            if current_id in self.visited:
                continue
            
            self.visited.add(current_id)
            self.exploration_order.append(current_id)  # Record exploration order
            
            # Optimization: Early termination if destination reached
            if current_id == dest_id:
                return self.distance[dest_id], self._reconstruct_path(dest_id), len(self.visited), self.exploration_order
            
            # =====================================================================
            # STEP 3: EDGE RELAXATION
            # =====================================================================
            # For each neighbor of current vertex, check if we can improve distance
            for edge in self.graph.get_neighbors(current_id):
                neighbor_id = edge.destination.id
                
                # Skip if neighbor already visited (optimization)
                if neighbor_id in self.visited:
                    continue
                
                # Calculate distance to neighbor through current vertex
                # Distance includes both base distance and congestion penalty
                edge_weight = edge.get_weight()
                new_distance = current_dist + edge_weight
                
                # If we found a shorter path to neighbor, update it
                if new_distance < self.distance[neighbor_id]:
                    # Update distance to this neighbor
                    self.distance[neighbor_id] = new_distance
                    # Update parent for path reconstruction
                    self.parent[neighbor_id] = current_id
                    # Add updated neighbor to priority queue
                    # Time: O(log V)
                    heapq.heappush(pq, (new_distance, neighbor_id))
        
        # No path found from source to destination
        return float('inf'), [], len(self.visited), self.exploration_order
    
    def find_all_shortest_paths(self, source_id: int) -> Dict[int, Tuple[float, List[int]]]:
        """
        Find shortest paths from source to ALL other buildings
        
        Useful for pre-computing all routes from a major hub
        (e.g., "All routes from Main Gate")
        
        Args:
            source_id: ID of source building
        
        Returns:
            Dictionary mapping destination_id to (distance, path)
        
        TIME COMPLEXITY: O(V × (V + E) log V) = O(V² log V) for all destinations
        
        This is less efficient than computing once from source, but shown for clarity
        """
        results = {}
        
        # Compute shortest path to each destination
        for dest_id in self.graph.buildings.keys():
            if dest_id != source_id:
                distance, path = self.find_shortest_path(source_id, dest_id)
                results[dest_id] = (distance, path)
        
        return results
    
    def _reconstruct_path(self, destination: int) -> List[int]:
        """
        Reconstruct the actual path from source to destination
        
        Using parent pointers, traces back from destination to source,
        then reverses to get source → destination path
        
        Args:
            destination: Target building ID
        
        Returns:
            List of building IDs representing the path
        
        Example:
            source=1, dest=7, parents={7:5, 5:3, 3:1, 1:None}
            Backtrack: 7→5→3→1→None
            Reverse: [1, 3, 5, 7]
        
        TIME COMPLEXITY: O(path_length) ≤ O(V)
        SPACE COMPLEXITY: O(path_length)
        """
        path = []
        current = destination
        
        # Backtrack from destination to source using parent pointers
        while current is not None:
            path.append(current)
            current = self.parent[current]
        
        # Reverse to get source → destination order
        return path[::-1]
    
    def get_shortest_path_details(self, source_id: int, dest_id: int) -> Dict:
        """
        Find shortest path and return detailed information
        
        Returns comprehensive information about the route including:
        - Total distance and time
        - Building names and coordinates
        - Step-by-step instructions
        
        Args:
            source_id: Starting building ID
            dest_id: Destination building ID
        
        Returns:
            Dictionary with detailed route information
        
        Example output:
            {
                'distance': 530.5,
                'building_count': 4,
                'path_ids': [1, 3, 5, 7],
                'path_details': [
                    {'id': 1, 'name': 'CSE Block', 'type': 'classroom'},
                    {'id': 3, 'name': 'Library', 'type': 'facility'},
                    ...
                ]
            }
        """
        distance, path = self.find_shortest_path(source_id, dest_id)
        
        if not path:
            return {
                'distance': float('inf'),
                'building_count': 0,
                'path_ids': [],
                'path_details': [],
                'reachable': False
            }
        
        # Build detailed path information
        path_details = []
        for building_id in path:
            building = self.graph.get_building(building_id)
            path_details.append({
                'id': building.id,
                'name': building.name,
                'type': building.building_type,
                'coordinates': (building.x, building.y)
            })
        
        return {
            'distance': distance,
            'building_count': len(path),
            'path_ids': path,
            'path_details': path_details,
            'reachable': True
        }
    
    def print_shortest_path(self, source_id: int, dest_id: int) -> None:
        """
        Print formatted shortest path information
        
        Displays route in human-readable format
        """
        distance, path = self.find_shortest_path(source_id, dest_id)
        
        source_name = self.graph.get_building(source_id).name
        dest_name = self.graph.get_building(dest_id).name
        
        print("\n" + "="*70)
        print(f"DIJKSTRA'S ALGORITHM - SHORTEST PATH")
        print("="*70)
        print(f"\nFrom: {source_name} (ID: {source_id})")
        print(f"To:   {dest_name} (ID: {dest_id})")
        
        if distance == float('inf'):
            print("\n❌ No path found - destination unreachable")
        else:
            print(f"\n✓ Shortest Distance: {distance:.2f} meters")
            print(f"✓ Number of stops: {len(path)}")
            
            # Print path with building names
            path_names = " → ".join([
                self.graph.get_building(bid).name for bid in path
            ])
            print(f"\n📍 Route: {path_names}")
            
            # Print step-by-step directions
            print(f"\nStep-by-step:")
            for i in range(len(path) - 1):
                from_id = path[i]
                to_id = path[i + 1]
                from_building = self.graph.get_building(from_id)
                to_building = self.graph.get_building(to_id)
                
                # Find edge distance
                edge_dist = self.graph.get_edge_distance(from_id, to_id)
                
                print(f"  {i+1}. From {from_building.name} to {to_building.name} "
                      f"({edge_dist:.1f}m)")
        
        print("="*70 + "\n")


# =====================================================================
# CONVENIENCE FUNCTIONS
# =====================================================================

def dijkstra_shortest_path(graph: CampusGraph, source: int, dest: int) -> Tuple[float, List[int]]:
    """
    Convenience function to find shortest path
    
    Quick way to use Dijkstra without creating planner instance
    
    Args:
        graph: CampusGraph instance
        source: Source building ID
        dest: Destination building ID
    
    Returns:
        Tuple of (distance, path)
    
    Usage:
        >>> distance, path = dijkstra_shortest_path(campus_graph, 1, 7)
        >>> print(f"Distance: {distance}m, Path: {path}")
    
    Time Complexity: O((V + E) log V)
    """
    planner = DijkstraRoutePlanner(graph)
    return planner.find_shortest_path(source, dest)


# =====================================================================
# EXAMPLE USAGE AND DEMONSTRATION
# =====================================================================

if __name__ == "__main__":
    """
    Demonstration of Dijkstra's algorithm
    """
    from graph import CampusGraph
    
    print("\n" + "="*70)
    print("DIJKSTRA'S ALGORITHM - CAMPUS ROUTE PLANNER DEMO")
    print("="*70 + "\n")
    
    # Create campus graph
    campus = CampusGraph()
    
    # Add buildings
    buildings = [
        (1, "Main Gate", 0, 0, "junction"),
        (2, "CSE Block", 100, 0, "classroom"),
        (3, "Library", 150, 100, "facility"),
        (4, "Cafeteria", 250, 100, "facility"),
        (5, "ECE Block", 200, 200, "classroom"),
        (6, "Sports Complex", 400, 150, "facility"),
    ]
    
    for bid, name, x, y, btype in buildings:
        campus.add_building(bid, name, x, y, btype)
    
    # Add pathways
    pathways = [
        (1, 2, 100, 10),    # Main Gate → CSE
        (2, 3, 120, 15),    # CSE → Library
        (3, 4, 150, 25),    # Library → Cafeteria
        (3, 5, 100, 8),     # Library → ECE
        (4, 5, 180, 20),    # Cafeteria → ECE
        (4, 6, 280, 5),     # Cafeteria → Sports
        (5, 6, 250, 3),     # ECE → Sports
    ]
    
    for b1, b2, dist, cong in pathways:
        campus.add_pathway(b1, b2, dist, cong)
    
    # Create route planner
    planner = DijkstraRoutePlanner(campus)
    
    # Test 1: Find route from Main Gate to Sports Complex
    print("\n[TEST 1] Main Gate → Sports Complex\n")
    planner.print_shortest_path(1, 6)
    
    # Test 2: Find route from CSE to ECE
    print("\n[TEST 2] CSE Block → ECE Block\n")
    planner.print_shortest_path(2, 5)
    
    # Test 3: Simulate congestion and recompute
    print("\n[TEST 3] CONGESTION SIMULATION\n")
    print("Cafeteria area experiencing heavy congestion!")
    campus.update_congestion(3, 4, 80)  # Library to Cafeteria: 80% congestion
    
    print("\nRecomputing route with new congestion levels...\n")
    planner.print_shortest_path(1, 6)
    
    # Test 4: All paths from source
    print("\n[TEST 4] All shortest paths from Main Gate\n")
    all_paths = planner.find_all_shortest_paths(1)
    
    print("Distances from Main Gate to all buildings:")
    print("-" * 50)
    for dest_id, (distance, path) in sorted(all_paths.items()):
        dest_name = campus.get_building(dest_id).name
        path_names = " → ".join([campus.get_building(bid).name for bid in path])
        print(f"To {dest_name:20} | Distance: {distance:6.1f}m | Path: {path_names}")
    
    print("\n" + "="*70 + "\n")
