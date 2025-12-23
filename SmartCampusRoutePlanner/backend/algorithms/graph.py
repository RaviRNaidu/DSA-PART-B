"""
================================================================================
GRAPH DATA STRUCTURE: Campus Route Planner
================================================================================

This module implements a weighted undirected graph using adjacency list
representation. The graph models a college campus where:
    - VERTICES (Nodes) = Campus buildings and key locations
    - EDGES (Connections) = Pathways connecting buildings
    - WEIGHTS = Distance in meters + real-time congestion

WHY ADJACENCY LIST?
───────────────────
For a campus graph with ~50 buildings and ~150 pathways:
    - Space: O(V + E) = O(50 + 150) = 200 units
    - vs. Adjacency Matrix: O(V²) = O(2500) units
    - Result: 92% MORE MEMORY EFFICIENT!

REAL-WORLD CAMPUS REPRESENTATION:
─────────────────────────────────
Buildings are connected by pathways. In graph terms:

    Cafeteria ─────(180m)───── Library
        │                         │
      (150m)                    (120m)
        │                         │
    Admin Office              ECE Block
        │                         │
      (100m)                    (200m)
        │                         │
    Main Gate ───────(400m)───── CSE Block

Each edge (pathway) has properties:
    - Distance: Base distance in meters
    - Congestion: Real-time traffic level (0-100%)
    - Accessibility: Path characteristics (stairs, ramps, etc.)

================================================================================
"""

from typing import Dict, List, Tuple, Optional, Set
from collections import defaultdict


class Building:
    """
    Represents a single campus location (VERTEX in graph theory)
    
    Examples of buildings:
    - Classrooms (CSE Block, ECE Block, Civil Block)
    - Facilities (Library, Cafeteria, Medical Center)
    - Administrative (Admin Office, Main Gate, Parking)
    - Others (Hostels, Sports Complex, etc.)
    
    Attributes:
        id (int): Unique identifier (e.g., 1, 2, 3, ...)
        name (str): Building name (e.g., "CSE Block")
        x (float): X coordinate on campus map (meters)
        y (float): Y coordinate on campus map (meters)
        building_type (str): Classification (classroom/facility/junction)
    """
    
    def __init__(self, id: int, name: str, x: float, y: float, 
                 building_type: str = "building"):
        """
        Initialize a building node
        
        Args:
            id: Unique identifier for this building
            name: Human-readable name
            x, y: Geographic coordinates on campus map
            building_type: Type of building (for categorization)
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        self.id = id
        self.name = name
        self.x = x
        self.y = y
        self.building_type = building_type
    
    def __repr__(self) -> str:
        """String representation for debugging"""
        return f"Building(id={self.id}, name='{self.name}', type={self.building_type})"
    
    def __eq__(self, other) -> bool:
        """Compare buildings by ID"""
        if isinstance(other, Building):
            return self.id == other.id
        return False
    
    def __hash__(self) -> int:
        """Make buildings hashable (for use in sets/dicts)"""
        return hash(self.id)


class Edge:
    """
    Represents a pathway between two buildings (WEIGHTED EDGE in graph)
    
    Real-world pathways have multiple properties:
    - Distance: How many meters to walk
    - Congestion: Current traffic level (affects travel time)
    - Accessibility: Whether wheelchair/accessible
    - Surface: Paved, grass, indoor, etc.
    
    Attributes:
        destination (Building): Target building of this edge
        distance (float): Base distance in meters
        congestion (float): Current congestion level 0-100%
        accessible (bool): Whether path is wheelchair accessible
    """
    
    def __init__(self, destination: Building, distance: float, 
                 congestion: float = 0.0, accessible: bool = True):
        """
        Initialize a pathway/edge
        
        Args:
            destination: Building this edge points to
            distance: Distance in meters (base weight)
            congestion: Current congestion level (0-100%)
            accessible: Whether wheelchair accessible
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        self.destination = destination
        self.distance = distance  # Base distance weight
        self.congestion = max(0, min(100, congestion))  # Clamp to 0-100
        self.accessible = accessible
    
    def get_weight(self) -> float:
        """
        Calculate the effective weight of this edge
        
        Weight = Base Distance + Congestion Penalty
        
        Example:
            Base distance: 100m
            Congestion: 30%
            Penalty: 100 × (30/100) = 30m
            Total weight: 130m
        
        This represents the actual travel distance accounting for traffic delays
        
        Time Complexity: O(1)
        """
        congestion_penalty = self.distance * (self.congestion / 100)
        return self.distance + congestion_penalty
    
    def __repr__(self) -> str:
        """String representation showing destination and weight"""
        return f"Edge(to={self.destination.name}, weight={self.get_weight():.1f}m)"


class CampusGraph:
    """
    Main Graph class: Represents entire campus as a weighted undirected graph
    
    Data Structure:
    ────────────────
        adjacency_list: Dict[int, List[Edge]]
        
        Maps building ID → List of edges to adjacent buildings
        
        Example:
            {
                1: [Edge(Building(2), 100), Edge(Building(3), 150)],
                2: [Edge(Building(1), 100), Edge(Building(4), 120)],
                3: [Edge(Building(1), 150), Edge(Building(5), 200)],
                ...
            }
    
    Why Adjacency List?
    ──────────────────
    For a SPARSE graph (most buildings aren't directly connected):
        - Only stores ACTUAL edges (not theoretical ones)
        - Space: O(V + E) instead of O(V²)
        - Iteration: O(neighbors) instead of O(V)
        - Perfect for Dijkstra's algorithm: O((V+E) log V)
    
    Properties:
        - UNDIRECTED: If there's a path from A to B, then B to A (both exist)
        - WEIGHTED: Each edge has a numeric weight (distance + congestion)
        - DYNAMIC: Can update weights in real-time (congestion changes)
    
    Real Campus Example:
    ───────────────────
    RVCE Campus (50 buildings, 150 pathways):
        Space with Adjacency List: 50 + 150 = 200 units
        Space with Matrix: 50 × 50 = 2,500 units
        Savings: 92% less memory!
    """
    
    def __init__(self):
        """
        Initialize an empty campus graph
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        # Adjacency list: building_id → [edges to neighbors]
        self.adjacency_list: Dict[int, List[Edge]] = defaultdict(list)
        
        # Building registry: building_id → Building object
        self.buildings: Dict[int, Building] = {}
    
    # =========================================================================
    # BASIC OPERATIONS: Adding vertices and edges
    # =========================================================================
    
    def add_building(self, id: int, name: str, x: float, y: float, 
                    building_type: str = "building") -> None:
        """
        Add a building (VERTEX) to the graph
        
        This creates a node in the graph. Buildings can exist without edges.
        
        Args:
            id: Unique building ID
            name: Building name (e.g., "CSE Block")
            x, y: Geographic coordinates
            building_type: Type of building
        
        Raises:
            ValueError: If building ID already exists
        
        Example:
            graph.add_building(1, "CSE Block", 0, 0, "classroom")
            graph.add_building(2, "Library", 100, 100, "facility")
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        if id in self.buildings:
            raise ValueError(f"Building with ID {id} already exists")
        
        # Create and store the building
        building = Building(id, name, x, y, building_type)
        self.buildings[id] = building
        
        # Initialize empty adjacency list for this building
        if id not in self.adjacency_list:
            self.adjacency_list[id] = []
        
        print(f"[OK] Added building: {name} (ID: {id}, Type: {building_type})")
    
    def add_pathway(self, building1_id: int, building2_id: int, 
                   distance: float, congestion: float = 0.0) -> None:
        """
        Add a bidirectional pathway (UNDIRECTED EDGE) between two buildings
        
        Creates a TWO-WAY connection (A→B and B→A) representing a physical
        pathway that can be traversed in both directions.
        
        Args:
            building1_id: ID of first building
            building2_id: ID of second building
            distance: Distance in meters
            congestion: Initial congestion level (0-100%)
        
        Raises:
            ValueError: If either building doesn't exist
        
        Example:
            graph.add_pathway(1, 2, 100, congestion=10)
            # Creates: CSE Block ←→ Library (100m, 10% congestion)
        
        Important: For UNDIRECTED graphs, always add edges BOTH ways!
            graph.adjacency_list[1] contains Edge(2, 100)
            graph.adjacency_list[2] contains Edge(1, 100)
        
        Time Complexity: O(1) amortized
        Space Complexity: O(1)
        """
        # Validate both buildings exist
        if building1_id not in self.buildings:
            raise ValueError(f"Building {building1_id} not found")
        if building2_id not in self.buildings:
            raise ValueError(f"Building {building2_id} not found")
        
        # Prevent self-loops (building to itself)
        if building1_id == building2_id:
            raise ValueError("Cannot create pathway from building to itself")
        
        # Get building objects for edges
        dest1 = self.buildings[building2_id]
        dest2 = self.buildings[building1_id]
        
        # Add edge from building1 to building2
        self.adjacency_list[building1_id].append(
            Edge(dest1, distance, congestion)
        )
        
        # Add edge from building2 to building1 (undirected!)
        self.adjacency_list[building2_id].append(
            Edge(dest2, distance, congestion)
        )
        
        building1_name = self.buildings[building1_id].name
        building2_name = self.buildings[building2_id].name
        print(f"[OK] Added pathway: {building1_name} <-> {building2_name} ({distance}m)")
    
    # =========================================================================
    # QUERYING OPERATIONS: Getting graph information
    # =========================================================================
    
    def get_neighbors(self, building_id: int) -> List[Edge]:
        """
        Get all adjacent buildings (neighbors) of a given building
        
        Returns list of edges from this building to all connected buildings.
        This is essentially returning a SINGLE ROW of the adjacency list.
        
        Args:
            building_id: ID of building to query
        
        Returns:
            List of Edge objects to neighboring buildings
        
        Example:
            neighbors = graph.get_neighbors(1)
            for edge in neighbors:
                print(f"Can reach {edge.destination.name} in {edge.distance}m")
        
        Time Complexity: O(1) - direct list access
        Space Complexity: O(degree) - size of neighbors list
        """
        return self.adjacency_list.get(building_id, [])
    
    def get_building(self, building_id: int) -> Optional[Building]:
        """
        Get a building object by ID
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return self.buildings.get(building_id)
    
    def has_edge(self, building1_id: int, building2_id: int) -> bool:
        """
        Check if a direct pathway exists between two buildings
        
        Time Complexity: O(degree of building1)
        Space Complexity: O(1)
        """
        for edge in self.get_neighbors(building1_id):
            if edge.destination.id == building2_id:
                return True
        return False
    
    def get_edge_distance(self, building1_id: int, building2_id: int) -> Optional[float]:
        """
        Get the base distance of a direct pathway (without congestion)
        
        Time Complexity: O(degree of building1)
        Space Complexity: O(1)
        """
        for edge in self.get_neighbors(building1_id):
            if edge.destination.id == building2_id:
                return edge.distance
        return None
    
    # =========================================================================
    # MODIFICATION OPERATIONS: Updating graph state
    # =========================================================================
    
    def update_congestion(self, building1_id: int, building2_id: int, 
                         congestion: float) -> None:
        """
        Update the congestion level on a pathway (for REAL-TIME simulation)
        
        This simulates traffic conditions changing during the day:
        - 10-11 AM: High congestion near cafeteria (80%)
        - Noon-1 PM: Moderate congestion on main paths (40%)
        - 3-4 PM: Light traffic (10%)
        
        Args:
            building1_id: First building
            building2_id: Second building  
            congestion: New congestion level (0-100%)
        
        Example:
            # Cafeteria is now very busy!
            graph.update_congestion(1, 5, 80)
            
            # Then recompute shortest path (algorithm will avoid this route)
            distance, path = dijkstra(graph, 1, 7)
        
        Note: Updates BOTH directions (undirected graph)
        
        Time Complexity: O(degree) - must search adjacency lists
        Space Complexity: O(1)
        """
        # Clamp congestion to valid range
        congestion = max(0, min(100, congestion))
        
        # Update edge from building1 to building2
        for edge in self.adjacency_list[building1_id]:
            if edge.destination.id == building2_id:
                edge.congestion = congestion
                break
        
        # Update edge from building2 to building1 (undirected!)
        for edge in self.adjacency_list[building2_id]:
            if edge.destination.id == building1_id:
                edge.congestion = congestion
                break
        
        building1_name = self.buildings[building1_id].name
        building2_name = self.buildings[building2_id].name
        print(f"[OK] Updated congestion: {building1_name}<->{building2_name} = {congestion}%")
    
    def remove_pathway(self, building1_id: int, building2_id: int) -> bool:
        """
        Remove a pathway between two buildings (e.g., maintenance closure)
        
        Time Complexity: O(degree)
        Space Complexity: O(1)
        """
        removed = False
        
        # Remove from building1's neighbors
        self.adjacency_list[building1_id] = [
            edge for edge in self.adjacency_list[building1_id]
            if edge.destination.id != building2_id
        ]
        if len(self.adjacency_list[building1_id]) < len(
            self.get_neighbors(building1_id)):
            removed = True
        
        # Remove from building2's neighbors
        self.adjacency_list[building2_id] = [
            edge for edge in self.adjacency_list[building2_id]
            if edge.destination.id != building1_id
        ]
        
        return removed
    
    # =========================================================================
    # ANALYSIS OPERATIONS: Graph statistics and information
    # =========================================================================
    
    def get_graph_info(self) -> Dict:
        """
        Get comprehensive statistics about the graph
        
        Returns:
            Dictionary with graph metrics
        
        Time Complexity: O(E) - must count all edges
        Space Complexity: O(1)
        """
        num_vertices = len(self.buildings)
        # Each edge is stored twice (undirected), so divide by 2
        num_edges = sum(len(neighbors) for neighbors in self.adjacency_list.values()) // 2
        
        # Calculate average degree
        avg_degree = (2 * num_edges / num_vertices) if num_vertices > 0 else 0
        
        # Calculate sparsity
        max_possible_edges = (num_vertices * (num_vertices - 1)) // 2
        sparsity = 100 * (1 - num_edges / max_possible_edges) if max_possible_edges > 0 else 100
        
        return {
            'vertices': num_vertices,
            'edges': num_edges,
            'average_degree': avg_degree,
            'sparsity': sparsity,
            'space_complexity': f'O(V + E) = O({num_vertices} + {num_edges})',
        }
    
    def get_all_buildings(self) -> List[Building]:
        """Get all buildings in the graph"""
        return list(self.buildings.values())
    
    def get_vertex_count(self) -> int:
        """Get number of buildings (vertices)"""
        return len(self.buildings)
    
    def get_edge_count(self) -> int:
        """Get number of pathways (edges) - counted once, not twice"""
        return sum(len(neighbors) for neighbors in self.adjacency_list.values()) // 2
    
    # =========================================================================
    # DISPLAY OPERATIONS: Visualization and debugging
    # =========================================================================
    
    def print_adjacency_list(self) -> None:
        """
        Print the entire adjacency list representation
        
        Shows the graph structure clearly:
        
        Example output:
            CSE Block (ID: 1):
              → Library: 100.0m (congestion: 10%)
              → Cafeteria: 150.0m (congestion: 20%)
            
            Library (ID: 2):
              → CSE Block: 100.0m (congestion: 10%)
              → ECE Block: 120.0m (congestion: 5%)
        """
        print("\n" + "="*70)
        print("CAMPUS GRAPH - ADJACENCY LIST REPRESENTATION")
        print("="*70)
        
        for building_id in sorted(self.buildings.keys()):
            building = self.buildings[building_id]
            neighbors = self.get_neighbors(building_id)
            
            print(f"\n{building.name} (ID: {building_id}, Type: {building.building_type})")
            
            if neighbors:
                for edge in neighbors:
                    print(f"  → {edge.destination.name:20} | "
                          f"Distance: {edge.distance:6.1f}m | "
                          f"Weight: {edge.get_weight():6.1f}m | "
                          f"Congestion: {edge.congestion:5.1f}%")
            else:
                print("  (No connections)")
        
        print("\n" + "="*70 + "\n")
    
    def print_graph_statistics(self) -> None:
        """Print detailed statistics about the graph"""
        info = self.get_graph_info()
        
        print("\n" + "="*70)
        print("GRAPH STATISTICS")
        print("="*70)
        print(f"Buildings (Vertices):      {info['vertices']}")
        print(f"Pathways (Edges):          {info['edges']}")
        print(f"Average Degree:            {info['average_degree']:.2f}")
        print(f"Graph Sparsity:            {info['sparsity']:.1f}%")
        print(f"Space Complexity:          {info['space_complexity']}")
        print("="*70 + "\n")
    
    def __repr__(self) -> str:
        """String representation of the graph"""
        return (f"CampusGraph(buildings={self.get_vertex_count()}, "
                f"pathways={self.get_edge_count()})")
    
    def __str__(self) -> str:
        """Pretty string representation"""
        info = self.get_graph_info()
        return (f"Campus Graph:\n"
                f"  Buildings: {info['vertices']}\n"
                f"  Pathways: {info['edges']}\n"
                f"  Sparsity: {info['sparsity']:.1f}%")


# =====================================================================
# EXAMPLE USAGE: Creating and using the campus graph
# =====================================================================

if __name__ == "__main__":
    """
    Demonstration of the campus graph implementation
    """
    
    print("\n" + "="*70)
    print("SMART CAMPUS ROUTE PLANNER - GRAPH IMPLEMENTATION DEMO")
    print("="*70 + "\n")
    
    # Create an empty graph
    campus = CampusGraph()
    
    # Add buildings (vertices)
    print("Step 1: Adding Campus Buildings\n")
    buildings = [
        (1, "Main Gate", 0, 0, "junction"),
        (2, "CSE Block", 100, 0, "classroom"),
        (3, "Library", 150, 100, "facility"),
        (4, "Cafeteria", 250, 100, "facility"),
        (5, "ECE Block", 200, 200, "classroom"),
        (6, "Sports Complex", 400, 150, "facility"),
        (7, "Admin Office", 50, 50, "administrative"),
    ]
    
    for bid, name, x, y, btype in buildings:
        campus.add_building(bid, name, x, y, btype)
    
    # Add pathways (edges)
    print("\nStep 2: Adding Campus Pathways\n")
    pathways = [
        (1, 2, 100, 5),     # Main Gate ← → CSE Block
        (1, 7, 80, 10),     # Main Gate ← → Admin Office
        (2, 3, 120, 15),    # CSE Block ← → Library
        (3, 4, 150, 25),    # Library ← → Cafeteria
        (3, 5, 100, 8),     # Library ← → ECE Block
        (4, 5, 180, 20),    # Cafeteria ← → ECE Block
        (4, 6, 280, 5),     # Cafeteria ← → Sports Complex
        (5, 6, 250, 3),     # ECE Block ← → Sports Complex
    ]
    
    for b1, b2, dist, cong in pathways:
        campus.add_pathway(b1, b2, dist, cong)
    
    # Display graph information
    print("\nStep 3: Graph Analysis\n")
    campus.print_graph_statistics()
    campus.print_adjacency_list()
    
    # Test specific queries
    print("\nStep 4: Query Operations\n")
    
    # Check neighbors of CSE Block
    print(f"Neighbors of CSE Block (ID: 2):")
    for edge in campus.get_neighbors(2):
        print(f"  - {edge.destination.name}: {edge.get_weight():.1f}m total weight")
    
    # Update congestion simulation
    print("\n[SIMULATION] Lunch time - Cafeteria area congestion increases to 70%!\n")
    campus.update_congestion(3, 4, 70)
    
    # Show updated weights
    print(f"Updated weights around Cafeteria:")
    for edge in campus.get_neighbors(4):
        print(f"  - {edge.destination.name}: {edge.get_weight():.1f}m total weight")
    
    print("\n" + "="*70 + "\n")
