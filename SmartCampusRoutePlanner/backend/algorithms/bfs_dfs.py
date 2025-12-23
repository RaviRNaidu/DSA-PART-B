"""
================================================================================
BFS & DFS TRAVERSAL ALGORITHMS FOR CAMPUS GRAPH
================================================================================

This module implements Breadth-First Search (BFS) and Depth-First Search (DFS)
algorithms for campus network traversal and analysis.

KEY FEATURES:
─────────────
1. BFS Algorithm:
   - Used for finding shortest path in unweighted graphs
   - Checks reachability from a source vertex
   - Explores all vertices at distance k before distance k+1
   - Time: O(V+E), Space: O(V)
   
2. DFS Algorithm:
   - Used for connectivity analysis
   - Detects cycles in directed graphs
   - Performs topological sorting
   - Time: O(V+E), Space: O(V)

REAL-WORLD USE CASES:
─────────────────────
1. EVACUATION PLANNING:
   - Find all students reachable from each building
   - Identify bottlenecks in evacuation routes
   - Ensure all buildings have multiple exit paths
   
2. NETWORK CONNECTIVITY:
   - Check if entire campus is connected
   - Identify disconnected buildings (maintenance risk)
   - Ensure network redundancy
   
3. EMERGENCY RESPONSE:
   - Find fastest path to emergency locations
   - Identify alternative routes if primary path blocked
   - Determine coverage areas for emergency vehicles

4. CAMPUS PLANNING:
   - Analyze connectivity of different zones
   - Plan new pathways to improve connectivity
   - Identify isolated clusters

================================================================================
"""

from collections import deque
from typing import Dict, List, Set, Tuple, Optional
from graph import CampusGraph


class BFSTraversal:
    """
    Breadth-First Search traversal for campus graph.
    
    BFS explores vertices in layers, visiting all neighbors at distance k
    before exploring vertices at distance k+1.
    
    ALGORITHM OVERVIEW:
    ──────────────────
    1. Start from source vertex
    2. Add source to queue and mark as visited
    3. While queue not empty:
       a) Dequeue vertex
       b) For each unvisited neighbor:
          - Mark as visited
          - Record parent (for path reconstruction)
          - Enqueue neighbor
    
    PROPERTIES:
    ──────────
    • Time Complexity: O(V + E) where V=vertices, E=edges
    • Space Complexity: O(V) for queue and visited set
    • Finds shortest path in unweighted graphs
    • Complete: Always finds solution if exists
    • Optimal: Finds shortest path guarantee
    
    APPLICATIONS:
    ────────────
    ✓ Reachability analysis (campus connectivity)
    ✓ Evacuation routing (distance layers)
    ✓ Network level discovery
    ✓ Shortest unweighted path
    """
    
    def __init__(self, graph: CampusGraph):
        """
        Initialize BFS traversal with campus graph.
        
        Args:
            graph (CampusGraph): The campus graph to traverse
        """
        self.graph = graph
        self.visited: Set[int] = set()
        self.parent: Dict[int, Optional[int]] = {}
        self.distance: Dict[int, int] = {}
        self.traversal_order: List[int] = []
    
    def traverse_from_source(self, source: int) -> Tuple[Set[int], Dict[int, int]]:
        """
        Perform BFS traversal starting from source vertex.
        
        Returns:
            Tuple containing:
            - visited: Set of all reachable vertices
            - distance: Dictionary of distances from source
        
        Time Complexity: O(V + E)
        Space Complexity: O(V)
        """
        
        # Initialize visited set, distances, parent tracking, and traversal order
        self.visited.clear()
        self.distance.clear()
        self.parent.clear()
        self.traversal_order.clear()
        
        # Queue for BFS: stores vertices to process
        queue = deque()
        
        # Start from source vertex
        queue.append(source)
        self.visited.add(source)
        self.distance[source] = 0
        self.parent[source] = None
        self.traversal_order.append(source)
        
        # Process vertices level by level
        while queue:
            current = queue.popleft()
            
            # Explore all neighbors of current vertex
            neighbors = self.graph.get_neighbors(current)
            
            for edge in neighbors:
                neighbor = edge.destination.id  # Extract ID from Building object
                
                # If not yet visited, add to queue
                if neighbor not in self.visited:
                    self.visited.add(neighbor)
                    self.distance[neighbor] = self.distance[current] + 1
                    self.parent[neighbor] = current
                    self.traversal_order.append(neighbor)
                    queue.append(neighbor)
        
        return self.visited, self.distance
    
    def check_reachability(self, source: int, destination: int) -> bool:
        """
        Check if destination is reachable from source using BFS.
        
        Real-World Use:
        - Verify building connectivity for emergency services
        - Confirm evacuation routes are viable
        - Check network accessibility
        
        Args:
            source (int): Starting building ID
            destination (int): Target building ID
        
        Returns:
            bool: True if destination reachable from source
        
        Time Complexity: O(V + E) worst case
        """
        visited, _ = self.traverse_from_source(source)
        return destination in visited
    
    def get_reachable_vertices(self, source: int) -> Dict[int, Tuple[int, List[int]]]:
        """
        Get all reachable vertices from source with distance and path.
        
        Returns dictionary with building info and evacuation distance.
        
        Args:
            source (int): Starting building ID
        
        Returns:
            Dict with format:
            {
                building_id: (distance, [path]),
                ...
            }
        
        Example Use Case - EVACUATION PLANNING:
        - Distance represents number of pathway hops
        - Path shows which buildings to traverse
        - Helps prioritize evacuation (nearest first)
        
        Time Complexity: O(V + E)
        """
        visited, distances = self.traverse_from_source(source)
        
        result = {}
        
        for building_id in visited:
            distance = distances[building_id]
            
            # Reconstruct path using parent pointers
            path = []
            current = building_id
            while current is not None:
                path.append(current)
                current = self.parent[current]
            path.reverse()
            
            result[building_id] = (distance, path)
        
        return result
    
    def find_furthest_building(self, source: int) -> Tuple[int, int]:
        """
        Find the furthest building from source (maximum distance).
        
        Real-World Use:
        - Identify buildings requiring longest evacuation time
        - Plan resources for farthest locations
        - Assess campus layout efficiency
        
        Args:
            source (int): Starting building ID
        
        Returns:
            Tuple of (building_id, distance)
        
        Time Complexity: O(V + E)
        """
        visited, distances = self.traverse_from_source(source)
        
        if not distances:
            return None, 0
        
        furthest = max(distances.items(), key=lambda x: x[1])
        return furthest[0], furthest[1]
    
    def get_reachable_at_distance(self, source: int, k: int) -> Set[int]:
        """
        Find all vertices exactly k hops away from source.
        
        Real-World Use:
        - Evacuation wave planning (stage 1: 1 hop, stage 2: 2 hops)
        - Resource distribution (prioritize closer buildings first)
        - Communication broadcast levels
        
        Args:
            source (int): Starting building
            k (int): Distance (number of hops)
        
        Returns:
            Set of building IDs at distance k
        
        Time Complexity: O(V + E)
        """
        visited, distances = self.traverse_from_source(source)
        
        return {vertex for vertex in distances if distances[vertex] == k}
    
    def print_bfs_traversal(self, source: int) -> None:
        """
        Print BFS traversal results in level-by-level format.
        
        Shows evacuation layers:
        - Layer 0: Source building
        - Layer 1: Immediate neighbors (closest exits)
        - Layer 2: Next level buildings
        - etc.
        """
        visited, distances = self.traverse_from_source(source)
        
        source_building = self.graph.get_building(source)
        print(f"\nBFS Traversal from {source_building.name} (ID: {source})")
        print("=" * 70)
        
        # Group buildings by distance level
        levels = {}
        for building_id, distance in distances.items():
            if distance not in levels:
                levels[distance] = []
            levels[distance].append(building_id)
        
        # Print each level
        for level in sorted(levels.keys()):
            buildings = levels[level]
            print(f"\nEvacuation Level {level} ({len(buildings)} building(s)):")
            
            for building_id in buildings:
                building = self.graph.get_building(building_id)
                if level > 0:
                    parent_id = self.parent[building_id]
                    parent_name = self.graph.get_building(parent_id).name
                    print(f"  • {building.name:<20} (from {parent_name})")
                else:
                    print(f"  • {building.name:<20} (SOURCE)")


class DFSTraversal:
    """
    Depth-First Search traversal for campus graph.
    
    DFS explores as far as possible along each branch before backtracking.
    
    ALGORITHM OVERVIEW:
    ──────────────────
    1. Start from source vertex
    2. Mark source as visited
    3. For each unvisited neighbor:
       a) Recursively call DFS on neighbor
    4. After all neighbors explored, mark as "finished"
    
    PROPERTIES:
    ──────────
    • Time Complexity: O(V + E)
    • Space Complexity: O(V) for recursion stack
    • Detects cycles in graphs
    • Performs topological sort
    • Not guaranteed to find shortest path
    
    APPLICATIONS:
    ────────────
    ✓ Connectivity analysis (is entire campus connected?)
    ✓ Cycle detection (feedback paths in network)
    ✓ Topological sorting
    ✓ Strongly connected components
    ✓ Network redundancy checking
    """
    
    def __init__(self, graph: CampusGraph):
        """
        Initialize DFS traversal with campus graph.
        
        Args:
            graph (CampusGraph): The campus graph to traverse
        """
        self.graph = graph
        self.visited: Set[int] = set()
        self.discovery_time: Dict[int, int] = {}
        self.finish_time: Dict[int, int] = {}
        self.parent: Dict[int, Optional[int]] = {}
        self.time_counter = 0
        self.traversal_order: List[int] = []
    
    def _dfs_recursive(self, vertex: int, parent: Optional[int] = None) -> None:
        """
        Recursive helper function for DFS.
        
        Args:
            vertex (int): Current vertex to process
            parent (Optional[int]): Parent vertex in DFS tree
        """
        # Mark vertex as visited
        self.visited.add(vertex)
        self.discovery_time[vertex] = self.time_counter
        self.time_counter += 1
        self.parent[vertex] = parent
        self.traversal_order.append(vertex)
        
        # Explore all neighbors
        neighbors = self.graph.get_neighbors(vertex)
        
        for edge in neighbors:
            neighbor = edge.destination.id  # Extract ID from Building object
            
            if neighbor not in self.visited:
                self._dfs_recursive(neighbor, parent=vertex)
        
        # Mark finish time (when backtracking)
        self.finish_time[vertex] = self.time_counter
        self.time_counter += 1
    
    def traverse_from_source(self, source: int) -> List[int]:
        """
        Perform DFS traversal starting from source vertex.
        
        Returns vertices in order they were visited (depth-first).
        
        Args:
            source (int): Starting building ID
        
        Returns:
            List of building IDs in traversal order
        
        Time Complexity: O(V + E)
        Space Complexity: O(V)
        """
        # Reset state
        self.visited.clear()
        self.discovery_time.clear()
        self.finish_time.clear()
        self.parent.clear()
        self.time_counter = 0
        self.traversal_order.clear()
        
        # Start DFS from source
        self._dfs_recursive(source)
        
        return self.traversal_order
    
    def is_connected(self) -> bool:
        """
        Check if entire campus graph is connected.
        
        A connected graph means every building can reach every other building
        (possibly through intermediate buildings).
        
        Real-World Use:
        - Verify campus network is fully connected
        - Ensure no isolated buildings (emergency risk)
        - Validate network topology
        
        Returns:
            bool: True if all buildings reachable from any starting point
        
        Time Complexity: O(V + E)
        """
        if not self.graph.buildings:
            return True
        
        # Get any starting building
        start_building = next(iter(self.graph.buildings.keys()))
        
        self.traverse_from_source(start_building)
        
        # Connected if we visited all buildings
        return len(self.visited) == len(self.graph.buildings)
    
    def get_connected_components(self) -> List[Set[int]]:
        """
        Find all connected components in the graph.
        
        A connected component is a maximal set of vertices where every pair
        is connected by a path.
        
        Real-World Use:
        - Identify clusters of interconnected buildings
        - Find isolated zones
        - Plan network expansion
        
        Returns:
            List of sets, each set is a connected component
        
        Time Complexity: O(V + E)
        """
        visited_global: Set[int] = set()
        components: List[Set[int]] = []
        
        # For each unvisited vertex, start new component
        for building_id in self.graph.buildings.keys():
            if building_id not in visited_global:
                self.traverse_from_source(building_id)
                components.append(set(self.visited))
                visited_global.update(self.visited)
        
        return components
    
    def find_articulation_points(self) -> Set[int]:
        """
        Find articulation points (critical vertices) in the campus network.
        
        An articulation point is a vertex whose removal disconnects the graph.
        
        Real-World Use - CRITICAL INFRASTRUCTURE:
        - Identify buildings whose failure isolates other buildings
        - Plan redundant pathways for critical buildings
        - Emergency repair prioritization
        
        Example: If Admin Office is an articulation point, and it's
        blocked, all buildings beyond it become unreachable.
        
        Returns:
            Set of building IDs that are articulation points
        
        Time Complexity: O(V + E)
        Algorithm: Tarjan's articulation point algorithm
        """
        articulation_points: Set[int] = set()
        visited: Set[int] = set()
        discovery: Dict[int, int] = {}
        low: Dict[int, int] = {}
        parent: Dict[int, Optional[int]] = {}
        time_counter = [0]
        
        def dfs_ap(u: int) -> None:
            """
            Modified DFS to find articulation points.
            
            For each vertex, track:
            - discovery[u]: Time when vertex u was discovered
            - low[u]: Lowest discovery time reachable from u
            
            u is articulation point if:
            1. u is root and has 2+ children
            2. u is not root and has child v with low[v] >= discovery[u]
            """
            children = 0
            visited.add(u)
            discovery[u] = low[u] = time_counter[0]
            time_counter[0] += 1
            
            neighbors = self.graph.get_neighbors(u)
            
            for edge in neighbors:
                v = edge.destination.id  # Extract ID from Building object
                
                if v not in visited:
                    children += 1
                    parent[v] = u
                    dfs_ap(v)
                    
                    # Check if subtree rooted at v has back edge to ancestor of u
                    low[u] = min(low[u], low[v])
                    
                    # u is articulation point in two cases:
                    # 1. u is root of DFS tree and has 2+ children
                    if parent[u] is None and children > 1:
                        articulation_points.add(u)
                    
                    # 2. u is non-root and low[v] >= discovery[u]
                    if parent[u] is not None and low[v] >= discovery[u]:
                        articulation_points.add(u)
                
                elif v != parent.get(u):
                    # Back edge to ancestor
                    low[u] = min(low[u], discovery[v])
        
        # Find articulation points from each unvisited vertex
        for vertex in self.graph.buildings.keys():
            if vertex not in visited:
                parent[vertex] = None
                dfs_ap(vertex)
        
        return articulation_points
    
    def print_dfs_traversal(self, source: int) -> None:
        """
        Print DFS traversal in depth-first order.
        
        Shows the order in which buildings were explored (going deep first).
        """
        traversal = self.traverse_from_source(source)
        
        source_building = self.graph.get_building(source)
        print(f"\nDFS Traversal from {source_building.name} (ID: {source})")
        print("=" * 70)
        print(f"\nTraversal Order (Depth-First):")
        
        for i, building_id in enumerate(traversal, 1):
            building = self.graph.get_building(building_id)
            parent_id = self.parent[building_id]
            if parent_id is not None:
                parent_name = self.graph.get_building(parent_id).name
                print(f"  {i}. {building.name:<20} (parent: {parent_name}, "
                      f"discovery: {self.discovery_time[building_id]}, "
                      f"finish: {self.finish_time[building_id]})")
            else:
                print(f"  {i}. {building.name:<20} (SOURCE)")


# ============================================================================
# UTILITY FUNCTIONS FOR REAL-WORLD USE CASES
# ============================================================================

def analyze_campus_connectivity(campus: CampusGraph) -> None:
    """
    Complete connectivity analysis of campus network.
    
    Real-World Scenario:
    Campus administration needs to verify all buildings are safely connected
    and identify critical infrastructure points.
    
    Args:
        campus (CampusGraph): Campus network to analyze
    """
    print("\n" + "=" * 70)
    print("CAMPUS CONNECTIVITY ANALYSIS")
    print("=" * 70)
    
    # Initialize traversal algorithms
    dfs = DFSTraversal(campus)
    
    # Check overall connectivity
    is_connected = dfs.is_connected()
    print(f"\n✓ Campus Fully Connected: {'YES' if is_connected else 'NO'}")
    
    if not is_connected:
        print("⚠ WARNING: Campus has disconnected zones!")
        components = dfs.get_connected_components()
        print(f"  Number of isolated clusters: {len(components)}")
        for i, component in enumerate(components, 1):
            print(f"  Cluster {i}: {[campus.get_building(b).name for b in component]}")
    
    # Find articulation points (critical infrastructure)
    print(f"\n--- Critical Infrastructure Analysis ---")
    articulation_points = dfs.find_articulation_points()
    
    if articulation_points:
        print(f"✓ Found {len(articulation_points)} Critical Building(s):")
        print("  (Failure would disconnect other buildings)")
        for ap in articulation_points:
            building = campus.get_building(ap)
            print(f"  • {building.name} (ID: {ap})")
    else:
        print(f"✓ No critical bottlenecks detected (good redundancy)")


def analyze_evacuation_routes(campus: CampusGraph, source: int) -> None:
    """
    Analyze evacuation routes from a specific building.
    
    Real-World Scenario:
    Emergency coordinator needs to understand how to evacuate a building,
    showing distance levels for staged evacuation.
    
    Args:
        campus (CampusGraph): Campus network
        source (int): Source building for evacuation
    """
    print("\n" + "=" * 70)
    print("EVACUATION ROUTE ANALYSIS")
    print("=" * 70)
    
    bfs = BFSTraversal(campus)
    
    # Show BFS traversal (evacuation layers)
    bfs.print_bfs_traversal(source)
    
    # Find furthest building
    furthest_building, furthest_distance = bfs.find_furthest_building(source)
    if furthest_building:
        furthest_name = campus.get_building(furthest_building).name
        print(f"\n✓ Furthest Building: {furthest_name} at distance {furthest_distance} hops")
    
    # Show buildings by evacuation stage
    print(f"\n--- Evacuation by Stage ---")
    all_reachable = bfs.get_reachable_vertices(source)
    
    for stage in range(max(campus.buildings.keys()) + 1):
        buildings_at_stage = bfs.get_reachable_at_distance(source, stage)
        if buildings_at_stage:
            building_names = [campus.get_building(b).name for b in buildings_at_stage]
            print(f"Stage {stage} ({len(buildings_at_stage)} building(s)): {', '.join(building_names)}")
        else:
            break


def analyze_network_resilience(campus: CampusGraph) -> None:
    """
    Analyze network resilience and redundancy.
    
    Real-World Scenario:
    Network administrator wants to ensure campus has multiple paths
    and won't fail if one building/pathway goes offline.
    
    Args:
        campus (CampusGraph): Campus network
    """
    print("\n" + "=" * 70)
    print("NETWORK RESILIENCE ANALYSIS")
    print("=" * 70)
    
    bfs = BFSTraversal(campus)
    dfs = DFSTraversal(campus)
    
    # Check overall connectivity
    print(f"\n--- Overall Network Health ---")
    is_connected = dfs.is_connected()
    print(f"✓ Network Connected: {'YES' if is_connected else 'NO'}")
    
    # Check critical points
    articulation_points = dfs.find_articulation_points()
    print(f"✓ Critical Buildings (single points of failure): {len(articulation_points)}")
    
    if articulation_points:
        for ap in articulation_points:
            building = campus.get_building(ap)
            print(f"  • {building.name} (CRITICAL - redundancy needed)")
    
    # Average connectivity
    print(f"\n--- Connectivity Statistics ---")
    total_reachability = 0
    for building_id in campus.buildings.keys():
        reachable = bfs.get_reachable_vertices(building_id)
        total_reachability += len(reachable)
    
    avg_reachability = total_reachability / len(campus.buildings) if campus.buildings else 0
    print(f"✓ Average reachable buildings per source: {avg_reachability:.1f}/{len(campus.buildings)}")
    
    # Redundancy assessment
    redundancy = (avg_reachability - 1) / len(campus.buildings) if campus.buildings else 0
    if avg_reachability == len(campus.buildings):
        print(f"✓ Redundancy: EXCELLENT (all buildings fully connected)")
    elif avg_reachability > len(campus.buildings) * 0.8:
        print(f"✓ Redundancy: GOOD (most buildings have alternate paths)")
    else:
        print(f"⚠ Redundancy: POOR (consider adding pathways)")


if __name__ == "__main__":
    print("\nBFS & DFS Traversal Algorithms - Campus Network Analysis")
    print("=" * 70)
    print("\nTo use these algorithms:")
    print("  from bfs_dfs import BFSTraversal, DFSTraversal, analyze_campus_connectivity")
    print("\nExample:")
    print("  bfs = BFSTraversal(campus)")
    print("  reachable = bfs.get_reachable_vertices(source_building)")
    print("\nSee the code comments for detailed algorithm explanations.")
