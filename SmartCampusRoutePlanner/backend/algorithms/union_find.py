"""
Union-Find (Disjoint Set Union) Implementation for Campus Graph
===============================================================

This module implements the Union-Find data structure with path compression and
union by rank optimizations. It's used to efficiently track connected components
in the campus graph and detect when the network becomes disconnected.

Real-World Application: Construction Zones
===========================================
When construction work blocks pathways on campus, we need to quickly determine:
1. Which buildings become unreachable from others
2. How many separate zones are created
3. Which pathways are critical to maintain connectivity

Union-Find solves this efficiently by:
- Tracking which buildings belong to the same connected component
- Detecting when removing a pathway splits the campus into isolated clusters
- Finding the minimum set of pathways that must remain open

Time Complexity:
- Find: O(α(n)) ≈ O(1) with path compression
- Union: O(α(n)) ≈ O(1) with union by rank
- α(n) = inverse Ackermann function (extremely small, practically constant)

Space Complexity: O(n)

Where n = number of buildings (vertices) in the campus graph
"""

from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass


@dataclass
class UnionFindStats:
    """Statistics about union-find operations."""
    total_buildings: int
    total_pathways: int
    connected_components: int
    components_members: Dict[int, List[int]]
    operations_count: int


class UnionFind:
    """
    Union-Find (Disjoint Set Union) data structure with optimizations.
    
    Features:
    - Path Compression: When finding root, compress the path by pointing
      nodes directly to the root (O(1) amortized time)
    - Union by Rank: Always attach smaller tree under larger tree to
      keep height minimal (O(1) amortized time)
    
    The combination makes operations nearly constant time: O(α(n))
    """
    
    def __init__(self, n: int):
        """
        Initialize Union-Find structure for n elements.
        
        Args:
            n: Number of elements (buildings in campus)
            
        Example:
            uf = UnionFind(10)  # For 10 buildings (IDs: 1-10)
        """
        self.n = n
        self.parent = list(range(n + 1))  # parent[i] = i initially (each is own set)
        self.rank = [0] * (n + 1)         # rank[i] = 0 initially (all have rank 0)
        self.size = [1] * (n + 1)         # size[i] = 1 initially (each set has 1 element)
        self.operations_count = 0
    
    def find(self, x: int) -> int:
        """
        Find the root (representative) of the set containing x.
        
        Uses PATH COMPRESSION: When finding root, compress the path by
        pointing x directly to the root. This makes future finds faster.
        
        Args:
            x: Element to find root for
            
        Returns:
            Root (representative) of the set containing x
            
        Time Complexity: O(α(n)) ≈ O(1) amortized (inverse Ackermann)
        
        Example:
            root = uf.find(3)  # Find which set building 3 belongs to
        """
        self.operations_count += 1
        
        # Path Compression: If x is not its own parent, make it point to root
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # Recursive find with compression
        
        return self.parent[x]
    
    def union(self, x: int, y: int) -> bool:
        """
        Union two sets by their elements.
        
        Uses UNION BY RANK: Always attach the tree with smaller rank
        under the tree with larger rank. This keeps tree height minimal,
        making future finds faster.
        
        Args:
            x: Element from first set
            y: Element from second set
            
        Returns:
            True if union performed (sets were different)
            False if already in same set
            
        Time Complexity: O(α(n)) ≈ O(1) amortized
        
        Example:
            if uf.union(1, 2):  # Connect pathways from building 1 to building 2
                print("Pathway added, buildings now connected")
        """
        self.operations_count += 1
        
        # Find roots of both elements
        root_x = self.find(x)
        root_y = self.find(y)
        
        # Already in same set
        if root_x == root_y:
            return False
        
        # UNION BY RANK: Attach smaller tree under larger tree
        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y
            self.size[root_y] += self.size[root_x]
        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x
            self.size[root_x] += self.size[root_y]
        else:
            # Ranks are equal, pick one and increment its rank
            self.parent[root_y] = root_x
            self.size[root_x] += self.size[root_y]
            self.rank[root_x] += 1
        
        return True
    
    def is_connected(self, x: int, y: int) -> bool:
        """
        Check if two elements are in the same set (connected).
        
        Args:
            x: First element
            y: Second element
            
        Returns:
            True if x and y are in the same connected component
            
        Time Complexity: O(α(n)) ≈ O(1)
        
        Example:
            if uf.is_connected(3, 7):
                print("Buildings 3 and 7 are in same connected zone")
        """
        return self.find(x) == self.find(y)
    
    def get_connected_components(self) -> Dict[int, List[int]]:
        """
        Get all connected components.
        
        Returns:
            Dictionary mapping root element to list of elements in that component
            
        Time Complexity: O(n)
        
        Example:
            components = uf.get_connected_components()
            for root, members in components.items():
                print(f"Zone {root}: Buildings {members}")
        """
        components: Dict[int, List[int]] = {}
        
        for i in range(1, self.n + 1):
            root = self.find(i)
            if root not in components:
                components[root] = []
            components[root].append(i)
        
        return components
    
    def get_number_of_components(self) -> int:
        """
        Count number of connected components.
        
        Returns:
            Number of separate connected zones
            
        Time Complexity: O(n)
        
        Example:
            zones = uf.get_number_of_components()
            if zones > 1:
                print(f"ALERT: Campus split into {zones} zones!")
        """
        visited_roots: Set[int] = set()
        for i in range(1, self.n + 1):
            visited_roots.add(self.find(i))
        return len(visited_roots)
    
    def get_component_size(self, x: int) -> int:
        """
        Get size of the component containing element x.
        
        Args:
            x: Element to check
            
        Returns:
            Number of elements in the same component as x
            
        Time Complexity: O(α(n)) ≈ O(1)
        
        Example:
            zone_size = uf.get_component_size(5)
            print(f"Building 5's zone contains {zone_size} buildings")
        """
        root = self.find(x)
        return self.size[root]


class CampusUnionFind:
    """
    Campus-specific Union-Find operations.
    
    This wrapper provides convenient methods for working with campus
    graphs and simulating construction zone scenarios.
    """
    
    def __init__(self, campus_graph):
        """
        Initialize campus union-find from existing campus graph.
        
        Args:
            campus_graph: CampusGraph object with buildings and edges
        """
        self.campus = campus_graph
        self.building_count = len(campus_graph.adjacency_list)
        self.uf = UnionFind(self.building_count)
        
        # Build initial union-find from existing graph
        self._build_from_graph()
    
    def _build_from_graph(self):
        """Build union-find structure from campus graph."""
        visited_edges: Set[Tuple[int, int]] = set()
        
        for building_id in self.campus.adjacency_list:
            for edge in self.campus.adjacency_list[building_id]:
                # Get destination as integer ID
                destination = edge.destination.id if hasattr(edge.destination, 'id') else edge.destination
                
                # Avoid processing same edge twice (undirected graph)
                edge_pair = tuple(sorted([building_id, destination]))
                if edge_pair not in visited_edges:
                    self.uf.union(building_id, destination)
                    visited_edges.add(edge_pair)
    
    def check_connectivity(self, source: int, destination: int) -> bool:
        """
        Check if two buildings are in the same connected zone.
        
        Args:
            source: Source building ID
            destination: Destination building ID
            
        Returns:
            True if buildings are reachable through open pathways
            
        Example:
            if campus_uf.check_connectivity(1, 3):
                print("Can go from Main Gate to CSE Block")
        """
        return self.uf.is_connected(source, destination)
    
    def get_disconnection_analysis(self, blocked_pathway: Tuple[int, int]) -> Dict:
        """
        Analyze what happens if a specific pathway is blocked (construction zone).
        
        This is the KEY real-world application: Predict impact of construction.
        
        Args:
            blocked_pathway: Tuple of (building1_id, building2_id) that would be blocked
            
        Returns:
            Dictionary with analysis of campus disconnection
            
        Example:
            analysis = campus_uf.get_disconnection_analysis((1, 3))
            if analysis['becomes_disconnected']:
                print(f"CRITICAL: Blocking this pathway splits campus into {analysis['zones_created']} zones!")
                for zone in analysis['isolated_zones']:
                    print(f"  Zone {zone['zone_id']}: {zone['buildings']}")
        """
        # Create temporary union-find without the blocked pathway
        temp_uf = UnionFind(self.building_count)
        
        # Add all edges except the blocked one
        visited_edges: Set[Tuple[int, int]] = set()
        
        for building_id in self.campus.adjacency_list:
            for edge in self.campus.adjacency_list[building_id]:
                destination = edge.destination.id if hasattr(edge.destination, 'id') else edge.destination
                
                edge_pair = tuple(sorted([building_id, destination]))
                
                # Skip the blocked pathway
                blocked_pair = tuple(sorted(blocked_pathway))
                if edge_pair == blocked_pair:
                    continue
                
                if edge_pair not in visited_edges:
                    temp_uf.union(building_id, destination)
                    visited_edges.add(edge_pair)
        
        # Analyze the result
        original_components = self.uf.get_number_of_components()
        new_components = temp_uf.get_number_of_components()
        
        analysis = {
            'blocked_pathway': blocked_pathway,
            'becomes_disconnected': new_components > original_components,
            'original_zones': original_components,
            'zones_after_block': new_components,
            'new_zones_created': new_components - original_components,
            'isolated_zones': []
        }
        
        if analysis['becomes_disconnected']:
            # Get details of each isolated zone
            new_components_dict = temp_uf.get_connected_components()
            for zone_id, (root, members) in enumerate(new_components_dict.items(), 1):
                building_names = [self.campus.get_building(b).name for b in members]
                analysis['isolated_zones'].append({
                    'zone_id': zone_id,
                    'zone_root': root,
                    'building_count': len(members),
                    'buildings': building_names,
                    'building_ids': members
                })
        
        return analysis
    
    def get_critical_pathways(self) -> List[Dict]:
        """
        Find all CRITICAL pathways - ones that would disconnect the campus if blocked.
        
        This is essential for construction planning: know which areas must stay open.
        
        Returns:
            List of critical pathways with impact analysis
            
        Real-World Use Case:
            Before approving construction, facilities team checks:
            "If we block this area, can students still access medical center?"
            "Can emergency vehicles reach all buildings?"
            
        Example:
            critical = campus_uf.get_critical_pathways()
            print(f"CRITICAL PATHWAYS (DO NOT BLOCK):")
            for pathway in critical:
                print(f"  {pathway['pathway']} - Would isolate {len(pathway['affected_zones'])} zones")
        """
        critical_pathways = []
        visited_edges: Set[Tuple[int, int]] = set()
        
        for building_id in self.campus.adjacency_list:
            for edge in self.campus.adjacency_list[building_id]:
                destination = edge.destination.id if hasattr(edge.destination, 'id') else edge.destination
                
                edge_pair = tuple(sorted([building_id, destination]))
                if edge_pair in visited_edges:
                    continue
                visited_edges.add(edge_pair)
                
                # Test if blocking this edge disconnects campus
                analysis = self.get_disconnection_analysis(edge_pair)
                
                if analysis['becomes_disconnected']:
                    building1_name = self.campus.get_building(building_id).name
                    building2_name = self.campus.get_building(destination).name
                    
                    critical_pathways.append({
                        'pathway': f"{building1_name} ↔ {building2_name}",
                        'building_ids': edge_pair,
                        'becomes_disconnected': True,
                        'zones_created': analysis['zones_after_block'],
                        'isolated_zones': analysis['isolated_zones']
                    })
        
        return critical_pathways
    
    def get_construction_safety_report(self) -> Dict:
        """
        Generate a construction safety report for the entire campus.
        
        This helps facilities planning decide:
        1. Which areas can be closed for construction
        2. Which areas are essential to keep open
        3. Potential impact on campus operations
        
        Returns:
            Comprehensive safety analysis
            
        Example:
            report = campus_uf.get_construction_safety_report()
            print(report['summary'])
            print(f"CRITICAL AREAS (MUST STAY OPEN): {report['must_stay_open']}")
            print(f"FLEXIBLE AREAS (CAN CLOSE): {report['can_close']}")
        """
        critical_pathways = self.get_critical_pathways()
        components = self.uf.get_connected_components()
        
        # Identify which buildings are in critical pathways
        critical_buildings = set()
        for pathway in critical_pathways:
            building_id = pathway['building_ids'][0]
            critical_buildings.add(building_id)
        
        report = {
            'summary': f"Campus has {self.uf.get_number_of_components()} connected zone(s)",
            'total_buildings': self.building_count,
            'total_pathways': sum(len(edges) for edges in self.campus.adjacency_list.values()) // 2,
            'critical_pathway_count': len(critical_pathways),
            'critical_pathways': critical_pathways,
            'must_stay_open': [
                {
                    'building': self.campus.get_building(b).name,
                    'building_id': b,
                    'reason': 'Critical infrastructure hub'
                }
                for b in critical_buildings
            ],
            'can_close': [
                {
                    'building': self.campus.get_building(b).name,
                    'building_id': b
                }
                for b in self.campus.adjacency_list.keys()
                if b not in critical_buildings
            ],
            'connectivity_status': 'FULLY CONNECTED ✓' if self.uf.get_number_of_components() == 1 else 'PARTIALLY CONNECTED ✗'
        }
        
        return report
    
    def get_campus_zones(self) -> Dict[int, Dict]:
        """
        Get current campus zones (connected components).
        
        Returns:
            Dictionary mapping zone ID to zone details
            
        Example:
            zones = campus_uf.get_campus_zones()
            for zone_id, zone_info in zones.items():
                print(f"Zone {zone_id}: {zone_info['building_count']} buildings")
                print(f"  Buildings: {zone_info['building_names']}")
        """
        components = self.uf.get_connected_components()
        zones = {}
        
        for zone_id, (root, members) in enumerate(components.items(), 1):
            building_names = [self.campus.get_building(b).name for b in members]
            zones[zone_id] = {
                'zone_root': root,
                'building_count': len(members),
                'building_ids': members,
                'building_names': building_names,
                'is_connected': self.uf.get_number_of_components() == 1
            }
        
        return zones
    
    def get_stats(self) -> UnionFindStats:
        """
        Get statistics about union-find operations.
        
        Returns:
            UnionFindStats object with metrics
        """
        return UnionFindStats(
            total_buildings=self.building_count,
            total_pathways=sum(len(edges) for edges in self.campus.adjacency_list.values()) // 2,
            connected_components=self.uf.get_number_of_components(),
            components_members=self.uf.get_connected_components(),
            operations_count=self.uf.operations_count
        )


# ============================================================================
# Utility Functions for Real-World Scenarios
# ============================================================================

def simulate_construction_scenario(campus_graph, blocked_pathways: List[Tuple[int, int]]) -> Dict:
    """
    Simulate impact of multiple simultaneous construction zones.
    
    Real-World Use Case:
    Facilities director asks: "What if we close these three areas for maintenance?"
    
    Args:
        campus_graph: CampusGraph object
        blocked_pathways: List of pathways to block
        
    Returns:
        Impact analysis of construction
        
    Example:
        scenario = simulate_construction_scenario(
            campus,
            [(1, 3), (2, 4), (5, 6)]  # Three construction zones
        )
        print(f"Construction impact: {scenario['message']}")
    """
    # Create union-find without blocked pathways
    temp_uf = UnionFind(len(campus_graph.adjacency_list))
    visited_edges: Set[Tuple[int, int]] = set()
    
    blocked_set = set()
    for b1, b2 in blocked_pathways:
        blocked_set.add(tuple(sorted([b1, b2])))
    
    for building_id in campus_graph.adjacency_list:
        for edge in campus_graph.adjacency_list[building_id]:
            destination = edge.destination.id if hasattr(edge.destination, 'id') else edge.destination
            
            edge_pair = tuple(sorted([building_id, destination]))
            
            if edge_pair in blocked_set:
                continue
            
            if edge_pair not in visited_edges:
                temp_uf.union(building_id, destination)
                visited_edges.add(edge_pair)
    
    num_zones = temp_uf.get_number_of_components()
    components = temp_uf.get_connected_components()
    
    return {
        'blocked_pathways_count': len(blocked_pathways),
        'zones_created': num_zones,
        'is_campus_disconnected': num_zones > 1,
        'zones': components,
        'message': (
            f"✓ Campus remains connected" if num_zones == 1
            else f"✗ ALERT: Campus splits into {num_zones} separate zones!"
        )
    }


def find_redundant_pathways(campus_graph) -> List[Tuple[int, int]]:
    """
    Find pathways that are NOT critical (can be closed without disconnecting campus).
    
    Useful for: Maintenance planning, knowing which areas can safely have construction.
    
    Args:
        campus_graph: CampusGraph object
        
    Returns:
        List of non-critical pathways
    """
    campus_uf = CampusUnionFind(campus_graph)
    all_pathways = []
    visited_edges: Set[Tuple[int, int]] = set()
    
    for building_id in campus_graph.adjacency_list:
        for edge in campus_graph.adjacency_list[building_id]:
            destination = edge.destination.id if hasattr(edge.destination, 'id') else edge.destination
            edge_pair = tuple(sorted([building_id, destination]))
            
            if edge_pair not in visited_edges:
                all_pathways.append(edge_pair)
                visited_edges.add(edge_pair)
    
    # Get critical pathways
    critical_edges = set()
    for pathway in campus_uf.get_critical_pathways():
        critical_edges.add(tuple(sorted(pathway['building_ids'])))
    
    # Redundant pathways = all - critical
    redundant = [p for p in all_pathways if p not in critical_edges]
    
    return redundant
