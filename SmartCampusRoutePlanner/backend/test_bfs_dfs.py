"""
================================================================================
BFS & DFS TEST SCRIPT - CAMPUS TRAVERSAL DEMONSTRATIONS
================================================================================

This script demonstrates practical use cases for BFS and DFS algorithms
in campus network management, including:

✓ Connectivity verification (is campus fully connected?)
✓ Evacuation planning (staged evacuation by distance)
✓ Critical infrastructure identification (which buildings are bottlenecks?)
✓ Network resilience analysis (how robust is the network?)

WHY BOTH BFS AND DFS?
─────────────────────
• BFS explores LAYER BY LAYER - good for:
  - Shortest path (unweighted)
  - Evacuation planning (closest buildings first)
  - Distance-based analysis

• DFS explores DEPTH-FIRST - good for:
  - Connectivity checking (reaches all nodes)
  - Finding articulation points (critical buildings)
  - Cycle detection
  - Memory efficiency

IMPORTANT: Both algorithms visit ALL reachable nodes!
The difference is ORDER, not completeness.

For connectivity/resilience checking, both work equally well!

================================================================================
"""

import sys
import io
from pathlib import Path

# Force UTF-8 encoding for console output
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add algorithms module to path
sys.path.insert(0, str(Path(__file__).parent / 'algorithms'))

from graph import CampusGraph
from bfs_dfs import (
    BFSTraversal, 
    DFSTraversal,
    analyze_campus_connectivity,
    analyze_evacuation_routes,
    analyze_network_resilience
)


def setup_rvce_campus() -> CampusGraph:
    """Create and setup the RVCE campus graph for testing."""
    
    campus = CampusGraph()
    
    # Add 10 buildings
    campus.add_building(1, "Main Gate", 0, 0, "junction")
    campus.add_building(2, "Admin Office", 100, 100, "administrative")
    campus.add_building(3, "CSE Block", 200, 100, "classroom")
    campus.add_building(4, "Library", 300, 100, "facility")
    campus.add_building(5, "Cafeteria", 300, 200, "facility")
    campus.add_building(6, "ECE Block", 400, 100, "classroom")
    campus.add_building(7, "Sports Complex", 500, 100, "facility")
    campus.add_building(8, "Hostel Block A", 100, 300, "residential")
    campus.add_building(9, "Medical Center", 400, 200, "facility")
    campus.add_building(10, "Parking Area", 100, 200, "junction")
    
    # Add 13 pathways (edges) - removed ECE↔Hostel (Cafeteria is between them)
    campus.add_pathway(1, 2, 80)    # Main Gate ↔ Admin Office
    campus.add_pathway(2, 3, 120)   # Admin Office ↔ CSE Block
    campus.add_pathway(3, 4, 150)   # CSE Block ↔ Library
    campus.add_pathway(4, 5, 180)   # Library ↔ Cafeteria
    campus.add_pathway(5, 6, 200)   # Cafeteria ↔ ECE Block
    campus.add_pathway(1, 3, 100)   # Main Gate ↔ CSE Block
    campus.add_pathway(2, 4, 200)   # Admin Office ↔ Library
    campus.add_pathway(3, 6, 250)   # CSE Block ↔ ECE Block
    campus.add_pathway(1, 10, 150)  # Main Gate ↔ Parking Area
    campus.add_pathway(10, 8, 200)  # Parking Area ↔ Hostel Block A
    campus.add_pathway(3, 9, 280)   # CSE Block ↔ Medical Center
    campus.add_pathway(5, 7, 320)   # Cafeteria ↔ Sports Complex
    campus.add_pathway(6, 7, 280)   # ECE Block ↔ Sports Complex
    
    return campus


def demo_bfs_reachability(campus: CampusGraph) -> None:
    """
    DEMO 1: BFS for Reachability Analysis
    
    Real-World Scenario:
    Check which buildings are reachable in case of emergency from
    different starting points.
    """
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "DEMO 1: BFS REACHABILITY ANALYSIS" + " "*25 + "║")
    print("╚" + "="*68 + "╝")
    
    bfs = BFSTraversal(campus)
    
    # Test reachability from different buildings
    test_cases = [
        (1, "Main Gate"),
        (3, "CSE Block"),
        (8, "Hostel Block A")
    ]
    
    for source_id, source_name in test_cases:
        print(f"\n--- Checking Reachability from {source_name} ---")
        
        reachable = bfs.get_reachable_vertices(source_id)
        print(f"✓ Reachable buildings: {len(reachable)}/{len(campus.buildings)}")
        
        # Show distance to each reachable building
        for building_id in sorted(reachable.keys()):
            building = campus.get_building(building_id)
            distance, path = reachable[building_id]
            path_str = " → ".join([campus.get_building(b).name for b in path])
            print(f"  Distance {distance}: {building.name}")
            print(f"              Path: {path_str}")


def demo_bfs_evacuation_layers(campus: CampusGraph) -> None:
    """
    DEMO 2: BFS for Evacuation Planning
    
    Real-World Scenario:
    Emergency coordinator plans staged evacuation, showing which
    buildings evacuate in which order based on distance.
    """
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "DEMO 2: EVACUATION LAYER PLANNING" + " "*24 + "║")
    print("╚" + "="*68 + "╝")
    
    print("\n📍 Scenario: Emergency at Main Gate")
    print("   Plan staged evacuation from Main Gate to emergency area\n")
    
    analyze_evacuation_routes(campus, source=1)


def demo_dfs_connectivity(campus: CampusGraph) -> None:
    """
    DEMO 3: DFS for Connectivity Analysis
    
    Real-World Scenario:
    Network administrator verifies campus network is fully connected
    and identifies any isolated clusters.
    """
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "DEMO 3: DFS CONNECTIVITY ANALYSIS" + " "*24 + "║")
    print("╚" + "="*68 + "╝")
    
    dfs = DFSTraversal(campus)
    
    # Check if campus is connected
    print("\n--- Full Network Connectivity Check ---")
    is_connected = dfs.is_connected()
    
    if is_connected:
        print("✓ Campus is fully connected")
        print("  All buildings can reach all other buildings")
    else:
        print("⚠ Campus has disconnected zones!")
        components = dfs.get_connected_components()
        print(f"  Number of isolated clusters: {len(components)}")
        
        for i, component in enumerate(components, 1):
            buildings_in_component = [campus.get_building(b).name for b in component]
            print(f"  Cluster {i}: {buildings_in_component}")


def demo_dfs_traversal_order(campus: CampusGraph) -> None:
    """
    DEMO 4: DFS Traversal Order
    
    Real-World Scenario:
    Show the order in which buildings would be explored in a depth-first manner.
    """
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "DEMO 4: DFS TRAVERSAL ORDER" + " "*31 + "║")
    print("╚" + "="*68 + "╝")
    
    dfs = DFSTraversal(campus)
    
    print("\n--- DFS from Main Gate (Depth-First Exploration) ---")
    dfs.print_dfs_traversal(source=1)


def demo_critical_infrastructure(campus: CampusGraph) -> None:
    """
    DEMO 5: Critical Infrastructure Identification
    
    Real-World Scenario:
    Safety officer identifies which buildings are critical infrastructure
    points. If one of these buildings fails, the network becomes disconnected.
    
    This uses articulation point algorithm to find "bridges" in the network.
    """
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "DEMO 5: CRITICAL INFRASTRUCTURE" + " "*26 + "║")
    print("╚" + "="*68 + "╝")
    
    dfs = DFSTraversal(campus)
    
    print("\n🏢 Analyzing Critical Infrastructure Points")
    print("-" * 68)
    print("These buildings are critical - their failure isolates other buildings:\n")
    
    articulation_points = dfs.find_articulation_points()
    
    if articulation_points:
        print(f"⚠ Found {len(articulation_points)} critical building(s):\n")
        
        for ap in sorted(articulation_points):
            building = campus.get_building(ap)
            
            # Show what would be disconnected if this building failed
            print(f"  🔴 {building.name} (ID: {ap}) - CRITICAL")
            print(f"     Type: {building.building_type}")
            print(f"     Impact: If this building fails or is blocked,")
            print(f"             other buildings may become unreachable.")
            print(f"     Action: Install redundant pathways")
            print()
    else:
        print("✓ No critical bottlenecks found")
        print("  Campus has good network redundancy")


def demo_network_resilience(campus: CampusGraph) -> None:
    """
    DEMO 6: Network Resilience Analysis
    
    Real-World Scenario:
    System administrator assesses overall network health and resilience,
    checking redundancy and identifying weak points.
    """
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "DEMO 6: NETWORK RESILIENCE ANALYSIS" + " "*22 + "║")
    print("╚" + "="*68 + "╝")
    
    analyze_network_resilience(campus)


def demo_connectivity_overview(campus: CampusGraph) -> None:
    """
    DEMO 7: Complete Connectivity Overview
    
    Real-World Scenario:
    Campus administration reviews complete network status including
    connectivity, critical points, and resilience metrics.
    """
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "DEMO 7: COMPLETE CONNECTIVITY OVERVIEW" + " "*19 + "║")
    print("╚" + "="*68 + "╝")
    
    analyze_campus_connectivity(campus)


def demo_bfs_vs_dfs_comparison(campus: CampusGraph) -> None:
    """
    DEMO 8: BFS vs DFS Comparison
    
    Show how BFS and DFS explore the same graph differently
    """
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "DEMO 8: BFS vs DFS COMPARISON" + " "*28 + "║")
    print("╚" + "="*68 + "╝")
    
    bfs = BFSTraversal(campus)
    dfs = DFSTraversal(campus)
    
    source = 1
    source_name = campus.get_building(source).name
    
    print(f"\n--- Traversal Comparison from {source_name} ---\n")
    
    # BFS traversal (level by level)
    print("BFS (Level by Level - Good for evacuation):")
    bfs_order = bfs.traverse_from_source(source)
    bfs_traversal = " → ".join([campus.get_building(b).name for b in bfs.traversal_order])
    print(f"  Order: {bfs_traversal}")
    print(f"  Uses: Evacuation (closer buildings first)")
    print(f"        Shortest path in unweighted graph")
    print()
    
    # DFS traversal (depth first)
    print("DFS (Depth First - Good for connectivity checks):")
    dfs_order = dfs.traverse_from_source(source)
    dfs_traversal = " → ".join([campus.get_building(b).name for b in dfs_order])
    print(f"  Order: {dfs_traversal}")
    print(f"  Uses: Connectivity analysis")
    print(f"        Finding critical points")
    print(f"        Cycle detection")
    print()
    
    # Summary
    print("Key Differences:")
    print(f"  • BFS visits nodes layer by layer (breadth)")
    print(f"  • DFS goes deep along each branch (depth)")
    print(f"  • BFS guarantees shortest unweighted path")
    print(f"  • DFS uses less memory (no queue needed)")


def main():
    """Run all BFS/DFS demonstrations."""
    
    print("\n╔" + "="*68 + "╗")
    print("║" + " "*15 + "BFS & DFS TRAVERSAL DEMONSTRATIONS" + " "*18 + "║")
    print("║" + " "*10 + "Campus Network Connectivity Analysis" + " "*21 + "║")
    print("╚" + "="*68 + "╝")
    
    # Setup campus
    print("\n[SETUP] Creating RVCE Campus Graph...")
    campus = setup_rvce_campus()
    print(f"✓ Campus created with {len(campus.buildings)} buildings and "
          f"{len(campus.adjacency_list)} pathways")
    
    # Run all demonstrations
    demo_bfs_reachability(campus)
    demo_bfs_evacuation_layers(campus)
    demo_dfs_connectivity(campus)
    demo_dfs_traversal_order(campus)
    demo_critical_infrastructure(campus)
    demo_network_resilience(campus)
    demo_connectivity_overview(campus)
    demo_bfs_vs_dfs_comparison(campus)
    
    # Summary
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*15 + "TRAVERSAL ALGORITHMS SUMMARY" + " "*25 + "║")
    print("╚" + "="*68 + "╝")
    
    print("""
    BFS Algorithm (Breadth-First Search):
    ──────────────────────────────────────
    • Time: O(V + E)
    • Space: O(V)
    • Use When: Need distance/shortest unweighted path
    • Real-World: Evacuation planning, reachability checking
    
    DFS Algorithm (Depth-First Search):
    ───────────────────────────────────
    • Time: O(V + E)
    • Space: O(V)
    • Use When: Need connectivity, cycles, or topological order
    • Real-World: Critical infrastructure, network topology
    
    Campus Applications:
    ───────────────────
    ✓ Emergency Response: Find fastest evacuation routes (BFS)
    ✓ Network Redundancy: Identify critical points (DFS)
    ✓ Infrastructure Planning: Analyze connectivity (Both)
    ✓ Resource Allocation: Stage deployments by distance (BFS)
    ✓ Failure Analysis: Check impact of building closure (DFS)
    """)
    
    print("\n✓ All demonstrations completed successfully!")
    print("✓ Project ready for presentation to faculty\n")


if __name__ == "__main__":
    main()
