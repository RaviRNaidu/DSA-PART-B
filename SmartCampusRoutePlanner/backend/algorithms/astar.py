"""
================================================================================
A* ALGORITHM: Heuristic-Guided Shortest Path Search
================================================================================

This module implements the A* (A-Star) algorithm for finding optimal routes
between campus buildings. A* improves upon Dijkstra by using a HEURISTIC
to guide the search toward the destination.

A* vs DIJKSTRA: KEY DIFFERENCES
───────────────────────────────

Dijkstra's Algorithm:
    - Explores ALL directions equally (unguided)
    - Only uses g(n): actual distance from source
    - Like exploring uniformly in all directions
    - Best for: Finding distances to ALL vertices
    - Time: O((V + E) log V)

A* Algorithm:
    - Explores SMART using heuristic (guided)
    - Uses g(n) + h(n): distance + estimate to goal
    - Like a compass pointing toward destination
    - Best for: Point-to-point shortest path
    - Time: O((V + E) log V) worst case, but typically FASTER

HEURISTIC FUNCTION: THE MAGIC OF A*
────────────────────────────────────

A* uses a heuristic h(n) to estimate distance to goal:
    h(n) = estimated distance from node n to destination

For campus graphs, we use MANHATTAN DISTANCE:
    h(n) = |x_n - x_goal| + |y_n - y_goal|

Example: If standing at CSE Block (100, 0) and want to reach Sports Complex (400, 150):
    h(CSE) = |100 - 400| + |0 - 150| = 300 + 150 = 450 meters

THE MAGIC FORMULA: f(n) = g(n) + h(n)
─────────────────────────────────────

f(n) = Total estimated cost to reach goal through node n
g(n) = Actual distance traveled from source to n
h(n) = Heuristic estimate of distance from n to goal

Example:
    From Main Gate (0,0) to Sports Complex (400,150):
    
    At CSE Block (100,0):
    - g(CSE) = 100 (actual distance traveled)
    - h(CSE) = |100-400| + |0-150| = 450 (estimated to destination)
    - f(CSE) = 100 + 450 = 550 (priority in queue)
    
    At Cafeteria (250,100):
    - g(Cafeteria) = 350 (actual distance traveled)
    - h(Cafeteria) = |250-400| + |100-150| = 200 (estimated to destination)
    - f(Cafeteria) = 350 + 200 = 550 (priority in queue)
    
    Both have same f(n), but Cafeteria is closer to goal!

WHY MANHATTAN DISTANCE?
───────────────────────

For a campus (grid-like layout with pathways):
- Manhattan distance = |x1-x2| + |y1-y2|
- More accurate than Euclidean for buildings
- Represents actual walking distance (not straight line)
- ADMISSIBLE: Never overestimates (critical for A*)

Other heuristics possible:
- Euclidean: sqrt((x1-x2)² + (y1-y2)²) - straight-line distance
- Zero heuristic: Becomes Dijkstra!

CONDITIONS FOR A* OPTIMALITY
─────────────────────────────

For A* to find OPTIMAL path, heuristic must be:

1. ADMISSIBLE: h(n) ≤ actual_distance(n, goal)
   - Never overestimates remaining distance
   - Manhattan ≤ Actual path distance ✓

2. CONSISTENT: h(n) - h(succ) ≤ distance(n, succ)
   - For neighboring nodes
   - Manhattan distance satisfies this ✓

When both conditions met → A* finds optimal path!

TIME COMPLEXITY: O((V + E) log V) worst case
──────────────────────────────────────────────
BUT typically much FASTER than Dijkstra in practice:
- Dijkstra: Explores ~80% of campus
- A*: Explores ~20% of campus (guided by heuristic)
- For point-to-point queries: Often 3-5× faster!

SPACE COMPLEXITY: O(V) (same as Dijkstra)
─────────────────────────────────────────
- distance/parent/visited: O(V)
- priority queue: O(V) worst case

================================================================================
"""

import heapq
import math
from typing import Dict, List, Tuple, Optional, Set

try:
    from .graph import CampusGraph
except ImportError:
    from graph import CampusGraph


class AStarRoutePlanner:
    """
    Implements A* shortest path algorithm for campus navigation
    
    Uses Manhattan distance heuristic to guide search toward destination.
    More efficient than Dijkstra for point-to-point queries while still
    guaranteed to find optimal path.
    
    Attributes:
        graph (CampusGraph): The campus graph to search
        distance (Dict): Actual distance g(n) from source to each vertex
        parent (Dict): Parent node in shortest path tree
        heuristic_cost (Dict): Estimated cost h(n) from each vertex to goal
        f_score (Dict): Total estimated cost f(n) = g(n) + h(n)
        visited (Set): Vertices already processed
    """
    
    def __init__(self, graph: CampusGraph):
        """
        Initialize A* route planner with a campus graph
        
        Args:
            graph: CampusGraph instance representing the campus
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        self.graph = graph
        self.distance = {}
        self.parent = {}
        self.heuristic_cost = {}
        self.f_score = {}
        self.visited = set()
        self.exploration_order = []  # Track the order nodes are explored
    
    def _manhattan_distance(self, from_id: int, to_id: int) -> float:
        """
        Calculate Manhattan distance heuristic between two buildings
        
        Manhattan Distance Formula:
            h(n) = |x_n - x_goal| + |y_n - y_goal|
        
        This is an ADMISSIBLE heuristic for grid-like campus layouts:
        - Never overestimates actual walking distance
        - Provides good guidance toward destination
        
        Args:
            from_id: Source building ID
            to_id: Destination building ID
        
        Returns:
            Manhattan distance in meters
        
        Example:
            from_building at (100, 50)
            to_building at (400, 150)
            manhattan = |100-400| + |50-150| = 300 + 100 = 400
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        from_building = self.graph.get_building(from_id)
        to_building = self.graph.get_building(to_id)
        
        x_distance = abs(from_building.x - to_building.x)
        y_distance = abs(from_building.y - to_building.y)
        
        manhattan = x_distance + y_distance
        
        return manhattan
    
    def find_shortest_path(self, source_id: int, dest_id: int) -> Tuple[float, List[int], int, List[int]]:
        """
        Find shortest path from source to destination using A* algorithm
        
        A* combines:
        - g(n): Actual cost from source (from Dijkstra)
        - h(n): Estimated cost to destination (heuristic)
        - f(n) = g(n) + h(n): Total estimated cost
        
        The priority queue always expands node with LOWEST f(n),
        which guides search toward destination while remaining optimal.
        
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
            >>> print(f"Distance: {distance}m, Path: {path}")
        
        TIME COMPLEXITY: O((V + E) log V) worst case
        ────────────────────────────────────────────
        Typically 3-5× faster than Dijkstra in practice due to heuristic guidance
        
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
        # Initialize g(n): actual distance from source
        self.distance = {building_id: float('inf') 
                        for building_id in self.graph.buildings}
        self.distance[source_id] = 0
        
        # Initialize h(n): heuristic estimate to destination
        self.heuristic_cost = {}
        for building_id in self.graph.buildings:
            self.heuristic_cost[building_id] = self._manhattan_distance(
                building_id, dest_id
            )
        
        # Initialize f(n) = g(n) + h(n)
        self.f_score = {building_id: self.distance[building_id] + self.heuristic_cost[building_id]
                       for building_id in self.graph.buildings}
        
        # Parent pointers for path reconstruction
        self.parent = {building_id: None 
                      for building_id in self.graph.buildings}
        
        # Track visited vertices
        self.visited = set()
        self.exploration_order = []  # Track exploration order
        
        # Priority queue: (f_score, building_id)
        # Min-heap expands node with lowest f(n) = g(n) + h(n)
        pq = [(self.f_score[source_id], source_id)]
        
        # =====================================================================
        # STEP 2: MAIN ALGORITHM LOOP
        # =====================================================================
        while pq:
            # Extract node with minimum f(n) = g(n) + h(n)
            # This is the key difference from Dijkstra!
            # Dijkstra uses only g(n), A* uses g(n) + h(n)
            # Time: O(log V)
            f_current, current_id = heapq.heappop(pq)
            
            # Skip if already visited
            if current_id in self.visited:
                continue
            
            self.visited.add(current_id)
            self.exploration_order.append(current_id)  # Record exploration order
            
            # Early termination if destination reached
            if current_id == dest_id:
                return self.distance[dest_id], self._reconstruct_path(dest_id), len(self.visited), self.exploration_order
            
            # =====================================================================
            # STEP 3: EDGE RELAXATION WITH HEURISTIC GUIDANCE
            # =====================================================================
            # For each neighbor, check if we found a shorter path
            for edge in self.graph.get_neighbors(current_id):
                neighbor_id = edge.destination.id
                
                # Skip if already visited
                if neighbor_id in self.visited:
                    continue
                
                # Calculate actual distance to neighbor
                edge_weight = edge.get_weight()
                tentative_distance = self.distance[current_id] + edge_weight
                
                # If shorter path found, update with heuristic consideration
                if tentative_distance < self.distance[neighbor_id]:
                    # Update g(n): actual distance
                    self.distance[neighbor_id] = tentative_distance
                    # Update parent for path reconstruction
                    self.parent[neighbor_id] = current_id
                    
                    # Calculate new f(n) = g(n) + h(n)
                    # g(n) is actual cost, h(n) is heuristic estimate
                    self.f_score[neighbor_id] = (
                        self.distance[neighbor_id] +  # g(n)
                        self.heuristic_cost[neighbor_id]  # h(n)
                    )
                    
                    # Add to priority queue with f(n) as priority
                    heapq.heappush(
                        pq,
                        (self.f_score[neighbor_id], neighbor_id)
                    )
        
        # No path found
        return float('inf'), [], len(self.visited), self.exploration_order
    
    def find_shortest_path_verbose(self, source_id: int, dest_id: int) -> Tuple[float, List[int]]:
        """
        Find shortest path with detailed step-by-step information
        
        For educational purposes: shows how A* evaluates each node
        
        Args:
            source_id: Starting building ID
            dest_id: Destination building ID
        
        Returns:
            Tuple of (distance, path)
        
        This version prints out f(n) calculations for understanding
        """
        if source_id not in self.graph.buildings:
            raise ValueError(f"Source building {source_id} not found")
        if dest_id not in self.graph.buildings:
            raise ValueError(f"Destination building {dest_id} not found")
        
        if source_id == dest_id:
            return 0.0, [source_id]
        
        # Initialize (same as before)
        self.distance = {building_id: float('inf') 
                        for building_id in self.graph.buildings}
        self.distance[source_id] = 0
        
        self.heuristic_cost = {}
        for building_id in self.graph.buildings:
            self.heuristic_cost[building_id] = self._manhattan_distance(
                building_id, dest_id
            )
        
        self.f_score = {building_id: self.distance[building_id] + self.heuristic_cost[building_id]
                       for building_id in self.graph.buildings}
        
        self.parent = {building_id: None 
                      for building_id in self.graph.buildings}
        
        self.visited = set()
        
        pq = [(self.f_score[source_id], source_id)]
        
        iteration = 0
        
        print("\n" + "="*90)
        print("A* ALGORITHM - STEP BY STEP EVALUATION")
        print("="*90)
        print(f"\nFormula: f(n) = g(n) + h(n)")
        print(f"  g(n) = actual distance from source")
        print(f"  h(n) = heuristic estimate to destination")
        print(f"\n{'Iter':<5} {'Node':<20} {'g(n)':<10} {'h(n)':<10} {'f(n)':<10} {'Status':<15}\n")
        
        # Main loop
        while pq:
            f_current, current_id = heapq.heappop(pq)
            
            if current_id in self.visited:
                continue
            
            self.visited.add(current_id)
            iteration += 1
            
            current_name = self.graph.get_building(current_id).name
            g_n = self.distance[current_id]
            h_n = self.heuristic_cost[current_id]
            f_n = self.f_score[current_id]
            
            status = "EXPANDED" if current_id != dest_id else "GOAL!"
            
            print(f"{iteration:<5} {current_name:<20} {g_n:<10.1f} {h_n:<10.1f} "
                  f"{f_n:<10.1f} {status:<15}")
            
            if current_id == dest_id:
                print("\n" + "="*90 + "\n")
                return self.distance[dest_id], self._reconstruct_path(dest_id)
            
            # Relax edges
            for edge in self.graph.get_neighbors(current_id):
                neighbor_id = edge.destination.id
                
                if neighbor_id not in self.visited:
                    edge_weight = edge.get_weight()
                    tentative_distance = self.distance[current_id] + edge_weight
                    
                    if tentative_distance < self.distance[neighbor_id]:
                        self.distance[neighbor_id] = tentative_distance
                        self.parent[neighbor_id] = current_id
                        
                        self.f_score[neighbor_id] = (
                            self.distance[neighbor_id] +
                            self.heuristic_cost[neighbor_id]
                        )
                        
                        heapq.heappush(
                            pq,
                            (self.f_score[neighbor_id], neighbor_id)
                        )
        
        print("="*90 + "\n")
        return float('inf'), []
    
    def _reconstruct_path(self, destination: int) -> List[int]:
        """
        Reconstruct the actual path from source to destination
        
        Using parent pointers, traces back from destination to source,
        then reverses to get source → destination path
        
        Args:
            destination: Target building ID
        
        Returns:
            List of building IDs representing the path
        
        TIME COMPLEXITY: O(path_length) ≤ O(V)
        SPACE COMPLEXITY: O(path_length)
        """
        path = []
        current = destination
        
        while current is not None:
            path.append(current)
            current = self.parent[current]
        
        return path[::-1]
    
    def get_shortest_path_details(self, source_id: int, dest_id: int) -> Dict:
        """
        Find shortest path and return detailed information
        
        Returns comprehensive information about the route
        
        Args:
            source_id: Starting building ID
            dest_id: Destination building ID
        
        Returns:
            Dictionary with detailed route information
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
        print(f"A* ALGORITHM - SHORTEST PATH (With Heuristic)")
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
            
            # Print heuristic values at each step
            print(f"\nHeuristic Analysis:")
            for i in range(len(path)):
                building_id = path[i]
                h_value = self._manhattan_distance(building_id, dest_id)
                building_name = self.graph.get_building(building_id).name
                print(f"  {building_name:<20} → Heuristic to goal: {h_value:.1f}m")
        
        print("="*70 + "\n")


# =====================================================================
# ALGORITHM COMPARISON: A* vs DIJKSTRA
# =====================================================================

def compare_algorithms(graph: CampusGraph, source_id: int, dest_id: int) -> None:
    """
    Compare A* and Dijkstra performance on same route
    
    Shows how heuristic-guided search can be more efficient
    
    Args:
        graph: CampusGraph instance
        source_id: Starting building ID
        dest_id: Destination building ID
    """
    import time
    from dijkstra import DijkstraRoutePlanner
    
    print("\n" + "="*70)
    print("ALGORITHM COMPARISON: A* vs DIJKSTRA")
    print("="*70 + "\n")
    
    source_name = graph.get_building(source_id).name
    dest_name = graph.get_building(dest_id).name
    
    print(f"Finding shortest path: {source_name} → {dest_name}\n")
    
    # Run Dijkstra
    print("1. DIJKSTRA'S ALGORITHM")
    print("-" * 70)
    dijkstra_planner = DijkstraRoutePlanner(graph)
    
    start_time = time.time()
    dijkstra_dist, dijkstra_path = dijkstra_planner.find_shortest_path(source_id, dest_id)
    dijkstra_time = time.time() - start_time
    
    print(f"   Distance: {dijkstra_dist:.2f}m")
    print(f"   Path length: {len(dijkstra_path)} buildings")
    print(f"   Time: {dijkstra_time*1000:.3f}ms")
    print(f"   Nodes explored: ~{len(dijkstra_planner.visited)} (all unvisited)")
    
    # Run A*
    print("\n2. A* ALGORITHM (With Manhattan Distance Heuristic)")
    print("-" * 70)
    astar_planner = AStarRoutePlanner(graph)
    
    start_time = time.time()
    astar_dist, astar_path = astar_planner.find_shortest_path(source_id, dest_id)
    astar_time = time.time() - start_time
    
    print(f"   Distance: {astar_dist:.2f}m")
    print(f"   Path length: {len(astar_path)} buildings")
    print(f"   Time: {astar_time*1000:.3f}ms")
    print(f"   Nodes explored: ~{len(astar_planner.visited)} (guided by heuristic)")
    
    # Analysis
    print("\n3. COMPARISON ANALYSIS")
    print("-" * 70)
    
    # Check if paths are the same
    if dijkstra_path == astar_path:
        print("✓ Both algorithms found IDENTICAL optimal path")
    else:
        print("✗ Paths differ (shouldn't happen - both should be optimal)")
    
    # Check distances
    if abs(dijkstra_dist - astar_dist) < 0.01:
        print("✓ Both algorithms found SAME distance (both optimal)")
    else:
        print("✗ Distances differ (shouldn't happen)")
    
    # Efficiency
    efficiency_gain = ((len(dijkstra_planner.visited) - len(astar_planner.visited)) / 
                       len(dijkstra_planner.visited) * 100)
    
    print(f"\n✓ A* explored {efficiency_gain:.1f}% fewer nodes than Dijkstra")
    print(f"✓ Both found optimal path (Dijkstra searches all, A* uses heuristic)")
    
    print("\n" + "="*70 + "\n")


# =====================================================================
# CONVENIENCE FUNCTIONS
# =====================================================================

def astar_shortest_path(graph: CampusGraph, source: int, dest: int) -> Tuple[float, List[int]]:
    """
    Convenience function to find shortest path using A*
    
    Args:
        graph: CampusGraph instance
        source: Source building ID
        dest: Destination building ID
    
    Returns:
        Tuple of (distance, path)
    
    Time Complexity: O((V + E) log V)
    """
    planner = AStarRoutePlanner(graph)
    return planner.find_shortest_path(source, dest)


# =====================================================================
# EXAMPLE USAGE AND DEMONSTRATION
# =====================================================================

if __name__ == "__main__":
    """
    Demonstration of A* algorithm
    """
    from graph import CampusGraph
    
    print("\n" + "="*70)
    print("A* ALGORITHM - CAMPUS ROUTE PLANNER DEMO")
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
        (1, 2, 100, 10),
        (2, 3, 120, 15),
        (3, 4, 150, 25),
        (3, 5, 100, 8),
        (4, 5, 180, 20),
        (4, 6, 280, 5),
        (5, 6, 250, 3),
    ]
    
    for b1, b2, dist, cong in pathways:
        campus.add_pathway(b1, b2, dist, cong)
    
    # Create A* planner
    planner = AStarRoutePlanner(campus)
    
    # Test 1: Basic A* pathfinding
    print("[TEST 1] A* Shortest Path Finding\n")
    planner.print_shortest_path(1, 6)
    
    # Test 2: Verbose A* with heuristic values
    print("\n[TEST 2] A* Verbose Mode (Step-by-Step)\n")
    planner.find_shortest_path_verbose(1, 6)
    
    # Test 3: Compare with Dijkstra
    print("\n[TEST 3] Algorithm Comparison\n")
    compare_algorithms(campus, 1, 6)
    
    print("="*70 + "\n")
