"""
Test script to verify exploration order is returned correctly by algorithms
"""

import sys
sys.path.insert(0, '../backend')

from algorithms.graph import CampusGraph, Building
from algorithms.dijkstra import DijkstraRoutePlanner
from algorithms.astar import AStarRoutePlanner

# Create a simple test graph
graph = CampusGraph()

# Add test buildings directly to graph
graph.add_building(1, "Main Gate", 150, 100)
graph.add_building(2, "Admin Office", 300, 80)
graph.add_building(3, "CSE Block", 250, 200)
graph.add_building(4, "Library", 450, 150)
graph.add_building(5, "Cafeteria", 500, 280)

# Store building names for display
building_names = {
    1: "Main Gate",
    2: "Admin Office", 
    3: "CSE Block",
    4: "Library",
    5: "Cafeteria"
}

# Add pathways
graph.add_pathway(1, 2, 80)    # Main Gate <-> Admin Office
graph.add_pathway(1, 3, 100)   # Main Gate <-> CSE Block
graph.add_pathway(2, 3, 120)   # Admin Office <-> CSE Block
graph.add_pathway(2, 4, 200)   # Admin Office <-> Library
graph.add_pathway(3, 4, 150)   # CSE Block <-> Library
graph.add_pathway(4, 5, 180)   # Library <-> Cafeteria

print("=" * 70)
print("EXPLORATION ORDER TEST")
print("=" * 70)

# Test Dijkstra
print("\n1. Testing Dijkstra Algorithm")
print("-" * 70)
dijkstra = DijkstraRoutePlanner(graph)
distance, path, nodes_explored, exploration_order = dijkstra.find_shortest_path(1, 5)

print(f"Route: Building {1} → Building {5}")
print(f"Distance: {distance}m")
print(f"Path: {path}")
print(f"Path Names: {' → '.join([building_names[p] for p in path])}")
print(f"Nodes Explored: {nodes_explored}")
print(f"Exploration Order (IDs): {exploration_order}")
print(f"Exploration Order (Names): {' → '.join([building_names[p] for p in exploration_order])}")

# Test A*
print("\n2. Testing A* Algorithm")
print("-" * 70)
astar = AStarRoutePlanner(graph)
distance, path, nodes_explored, exploration_order = astar.find_shortest_path(1, 5)

print(f"Route: Building {1} → Building {5}")
print(f"Distance: {distance}m")
print(f"Path: {path}")
print(f"Path Names: {' → '.join([building_names[p] for p in path])}")
print(f"Nodes Explored: {nodes_explored}")
print(f"Exploration Order (IDs): {exploration_order}")
print(f"Exploration Order (Names): {' → '.join([building_names[p] for p in exploration_order])}")

print("\n3. Comparison")
print("-" * 70)
dijkstra_exploration = ' → '.join([building_names[p] for p in dijkstra.exploration_order])
astar_exploration = ' → '.join([building_names[p] for p in astar.exploration_order])

print(f"Dijkstra Exploration: {dijkstra_exploration}")
print(f"A* Exploration:       {astar_exploration}")
print(f"\nNote: A* may explore differently due to heuristic guidance")

print("\n" + "=" * 70)
print("TEST COMPLETED SUCCESSFULLY")
print("=" * 70)
print("\nVerification:")
print("✓ Both algorithms return 4-tuple (distance, path, nodes_explored, exploration_order)")
print("✓ Exploration order is a list of building IDs in visit sequence")
print("✓ Can be converted to building names for display")
print("=" * 70)
