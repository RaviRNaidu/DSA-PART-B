#!/usr/bin/env python
"""Test to compare node exploration between Dijkstra and A*"""

import sys
sys.path.insert(0, '.')

from algorithms.graph import CampusGraph, Building
from algorithms.dijkstra import DijkstraRoutePlanner
from algorithms.astar import AStarRoutePlanner

# Create campus
campus = CampusGraph()

# Add buildings with coordinates
campus.add_building(1, "Main Gate", 0, 0, "junction")
campus.add_building(2, "Admin Office", 100, 50, "administrative")
campus.add_building(3, "CSE Block", 100, 0, "classroom")
campus.add_building(4, "Library", 250, 0, "facility")
campus.add_building(5, "Cafeteria", 250, 100, "facility")
campus.add_building(6, "ECE Block", 350, 100, "classroom")
campus.add_building(7, "Sports Complex", 400, 150, "facility")
campus.add_building(8, "Hostel Block A", 200, 250, "residential")
campus.add_building(9, "Medical Center", 280, 50, "facility")
campus.add_building(10, "Parking Area", 150, 0, "junction")

# Add pathways
campus.add_pathway(1, 2, 80)   # Main Gate - Admin
campus.add_pathway(2, 3, 120)  # Admin - CSE
campus.add_pathway(3, 4, 150)  # CSE - Library
campus.add_pathway(4, 5, 180)  # Library - Cafeteria
campus.add_pathway(5, 6, 200)  # Cafeteria - ECE
campus.add_pathway(1, 3, 100)  # Main Gate - CSE (shortcut)
campus.add_pathway(2, 4, 200)  # Admin - Library
campus.add_pathway(3, 6, 250)  # CSE - ECE (shortcut)
campus.add_pathway(1, 10, 150) # Main Gate - Parking
campus.add_pathway(10, 8, 200) # Parking - Hostel
campus.add_pathway(8, 6, 150)  # Hostel - ECE
campus.add_pathway(3, 9, 280)  # CSE - Medical
campus.add_pathway(5, 7, 320)  # Cafeteria - Sports
campus.add_pathway(6, 7, 280)  # ECE - Sports

# Create planners
dijkstra = DijkstraRoutePlanner(campus)
astar = AStarRoutePlanner(campus)

# Test different routes
test_routes = [
    (1, 7, "Main Gate to Sports Complex"),
    (1, 10, "Main Gate to Parking"),
    (1, 9, "Main Gate to Medical Center"),
    (2, 7, "Admin to Sports Complex"),
    (3, 8, "CSE to Hostel"),
]

print("=" * 80)
print("DIJKSTRA vs A* - NODES EXPLORED COMPARISON")
print("=" * 80)

for source, dest, description in test_routes:
    d_dist, d_path, d_nodes = dijkstra.find_shortest_path(source, dest)
    a_dist, a_path, a_nodes = astar.find_shortest_path(source, dest)
    
    print(f"\n{description} ({source} → {dest}):")
    print(f"  Dijkstra: {d_nodes} nodes explored | Distance: {d_dist}m")
    print(f"  A*:       {a_nodes} nodes explored | Distance: {a_dist}m")
    print(f"  Difference: {d_nodes - a_nodes} fewer nodes with A*")
    print(f"  Path: {' → '.join([campus.buildings[bid].name for bid in a_path])}")

print("\n" + "=" * 80)
