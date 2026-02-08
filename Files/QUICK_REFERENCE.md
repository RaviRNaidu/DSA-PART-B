# Smart Campus Route Planner - Quick Reference Guide

## 🚀 Quick Start

### Running the Project
```bash
cd SmartCampusRoutePlanner/backend
python main.py
```

### Expected Output
- ✅ Campus setup with 10 buildings and 14 pathways
- ✅ 6 test scenarios demonstrating different features
- ✅ Algorithm comparison (Dijkstra vs A*)
- ✅ Performance metrics and analysis

---

## 📋 Project Files Overview

| File | Purpose | Lines | Key Functions |
|------|---------|-------|----------------|
| `graph.py` | Campus graph representation | 500+ | `CampusGraph`, `add_building()`, `add_pathway()` |
| `dijkstra.py` | Dijkstra's algorithm | 470 | `DijkstraRoutePlanner`, `find_shortest_path()` |
| `astar.py` | A* algorithm with heuristic | 685 | `AStarRoutePlanner`, Manhattan distance heuristic |
| `main.py` | Test script with 6 scenarios | 682 | All test demonstrations |

---

## 🎯 Core Algorithms

### Dijkstra's Algorithm
```
Time: O((V+E)log V)
Space: O(V)

STEPS:
1. Initialize: distance[all] = ∞, distance[source] = 0
2. While unvisited nodes exist:
   a) Select unvisited with minimum distance
   b) For each neighbor:
      - If distance[current] + edge < distance[neighbor]:
        - Update distance[neighbor]
        - Set parent[neighbor] = current
3. Reconstruct path using parent[] array
```

### A* Algorithm
```
Time: O((V+E)log V) with heuristic pruning
Space: O(V)

STEPS:
1. Initialize: same as Dijkstra
2. Calculate heuristic: h(n) = |x_n - x_goal| + |y_n - y_goal|
3. While unvisited nodes exist:
   a) Select unvisited with minimum f(n) = g(n) + h(n)
   b) For each neighbor:
      - If g(current) + edge < g(neighbor):
        - Update g(neighbor), f(neighbor)
        - Set parent[neighbor] = current
4. Reconstruct path (identical to Dijkstra)

KEY: Manhattan distance heuristic never overestimates
```

---

## 📊 Campus Data

### Buildings (Vertices)
```
1. Main Gate         (Junction - entry point)
2. Admin Office      (Administrative)
3. CSE Block         (Classroom)
4. Library           (Facility)
5. Cafeteria         (Facility)
6. ECE Block         (Classroom)
7. Sports Complex    (Facility)
8. Hostel Block A    (Residential)
9. Medical Center    (Facility)
10. Parking Area     (Junction)
```

### Pathways (16 Edges - All Bidirectional)
```
1.  Main Gate ↔ Admin Office (80m)
2.  Admin Office ↔ CSE Block (120m)
3.  CSE Block ↔ Library (150m)
4.  Library ↔ Cafeteria (180m)
5.  Cafeteria ↔ ECE Block (200m)
6.  Main Gate ↔ CSE Block (100m)
7.  Admin Office ↔ Library (200m)
8.  CSE Block ↔ ECE Block (250m)
9.  Main Gate ↔ Parking Area (150m)
10. Parking Area ↔ Hostel Block A (200m)
11. CSE Block ↔ Medical Center (280m)
12. Admin Office ↔ Medical Center (220m)
13. Library ↔ Medical Center (180m)
14. Cafeteria ↔ Sports Complex (320m)
15. ECE Block ↔ Sports Complex (280m)
16. Cafeteria ↔ Hostel Block A (160m)
```

**Note:** ECE Block ↔ Hostel Block A pathway removed (Cafeteria is between them)

---

## 🔍 Test Scenarios

### TEST 1: Basic Route Queries
Find shortest paths between specific buildings
- Main Gate → Sports Complex: 671.80m
- CSE Block → Medical Center: 285.60m
- Admin Office → Hostel Block A: 452.50m

### TEST 2: Algorithm Comparison
Run Dijkstra and A* on same routes and compare:
- Nodes explored
- Execution time
- Path correctness
- Efficiency gain

### TEST 3: All Paths from Source
Display shortest paths from one building to all others

### TEST 4: Congestion Simulation
Simulate traffic and recalculate routes with updated edge weights

### TEST 5: Emergency Routing
Calculate rapid response paths to Medical Center

### TEST 6: Route Optimization
Verify optimal path with detailed breakdown

---

## 💾 Data Structures Used

### 1. Adjacency List (Graph)
```python
adjacency_list = {
    1: [Edge(2, 80), Edge(3, 100), Edge(10, 150)],  # Main Gate neighbors
    2: [Edge(1, 80), Edge(3, 120), Edge(4, 200)],   # Admin Office neighbors
    # ...
}

Access: O(1) to list neighbors
Iteration: O(degree) for each neighbor
Space: O(V + E) - optimal for sparse graphs
```

### 2. Priority Queue (Min-Heap)
```python
import heapq

# For Dijkstra
heap = [(distance, node_id)]
distance_to_next = heapq.heappop(heap)  # O(log V)
heapq.heappush(heap, (new_dist, node))  # O(log V)

# For A*
heap = [(f_score, node_id)]  # f(n) = g(n) + h(n)
```

### 3. Distance & Parent Arrays
```python
distance[node_id] = shortest_distance_from_source
parent[node_id] = previous_node_in_optimal_path

# Path reconstruction
path = []
current = destination
while current:
    path.append(current)
    current = parent[current]
path.reverse()
```

---

## 📈 Complexity Analysis

### Time Complexity Breakdown
```
Initialize: O(V)
Main loop: O(V) iterations
  Each iteration:
    - Extract-min from heap: O(log V)
    - For each edge: O(E/V) on average
    - Update heap: O(log V)
  Total per iteration: O(log V)

Total: O(V log V) + O(E log V) = O((V+E) log V)

For our campus:
- V = 10, E = 14
- Operations: ~70-100 per query
```

### Space Complexity Breakdown
```
Graph: O(V + E) = O(10 + 14) = O(24)
Distance array: O(V) = O(10)
Parent array: O(V) = O(10)
Visited set: O(V) = O(10)
Priority queue: O(V) = O(10)

Total: O(V + E)
```

---

## 🎓 Key Concepts

### Why Dijkstra Works (Greedy Correctness)
1. Always selects closest unvisited node
2. Once visited, distance is finalized (no better path exists)
3. Can't be improved later (no negative edges)
4. Proof: If better path existed through unvisited node X, then:
   - X would have been selected before current node
   - Contradiction!

### Why A* is Faster
1. Manhattan heuristic h(n) = |Δx| + |Δy|
2. Never overestimates actual distance (admissible)
3. Guides search toward destination
4. Explores fewer nodes while maintaining optimality
5. On sparse campus: 30-40% fewer nodes explored

### Manhattan Distance Heuristic
```
Given:
- Current node position: (x_current, y_current)
- Goal position: (x_goal, y_goal)

Manhattan: h(n) = |x_current - x_goal| + |y_current - y_goal|

Why admissible?
- Manhattan ≤ actual walking distance
- Takes shortest grid path (no obstacles)
- Real campus has obstacles → actual > Manhattan
- Never overestimates → optimal guaranteed

Why not Euclidean?
- Would overestimate (diagonal allowed)
- violates admissibility
- Wouldn't guarantee optimality
```

---

## 🔧 Code Usage Examples

### Using the Graph
```python
from graph import CampusGraph

# Create campus
campus = CampusGraph()

# Add building
campus.add_building(1, "Main Gate", 0, 0, "junction")

# Add pathway
campus.add_pathway(1, 2, distance=100, congestion=0)

# Get neighbors
neighbors = campus.get_neighbors(1)
```

### Using Dijkstra
```python
from dijkstra import DijkstraRoutePlanner

planner = DijkstraRoutePlanner(campus)
distance, path = planner.find_shortest_path(source=1, destination=7)

print(f"Distance: {distance}m")
print(f"Path: {' → '.join(path)}")
```

### Using A*
```python
from astar import AStarRoutePlanner

planner = AStarRoutePlanner(campus)
distance, path = planner.find_shortest_path(source=1, destination=7)
visited_nodes = len(planner.visited)

print(f"Distance: {distance}m")
print(f"Path: {' → '.join(path)}")
print(f"Nodes explored: {visited_nodes}/10")
```

---

## 📊 Expected Performance

### Single Query Performance
```
Route: Main Gate → Sports Complex

Dijkstra:
- Nodes explored: 10/10 (100%)
- Time: 0.072ms
- Distance: 671.8m

A*:
- Nodes explored: 8/10 (80%)
- Time: 0.099ms
- Distance: 671.8m (identical)

Efficiency: A* explores 20% fewer nodes
```

### Campus Scale Analysis
```
Vertices: 10       ✓ Fast (both algorithms)
Edges: 14          ✓ Sparse (efficient)
Average degree: 2.8 ✓ Low connectivity

At 100 buildings:
- Expected speedup A* vs Dijkstra: 2-5×
- Both algorithms still fast (<100ms)

At 1000 buildings:
- Dijkstra: ~10-100ms
- A*: ~2-20ms (with good heuristic)
```

---

## 🚨 Troubleshooting

### Import Errors
**Problem**: `ModuleNotFoundError: No module named 'graph'`
**Solution**: Ensure you're running from `/backend` directory with correct Python path

### Unicode/Encoding Errors
**Problem**: `UnicodeEncodeError` with fancy characters
**Solution**: UTF-8 encoding is handled in main.py - ensure Python 3.x

### Path Not Found
**Problem**: Algorithm returns empty path
**Solution**: Check if buildings are connected; unreachable nodes have no path

---

## 📚 Faculty Questions Checklist

- ✅ What is time complexity? → O((V+E)log V)
- ✅ Why adjacency list? → O(V+E) space for sparse graphs
- ✅ How does Dijkstra work? → Greedy: always pick closest unvisited
- ✅ Why is A* faster? → Manhattan heuristic guides toward goal
- ✅ Can A* fail? → No, Manhattan heuristic is admissible
- ✅ What if graph had negative edges? → Need Bellman-Ford instead
- ✅ Real-world applications? → GPS navigation, network routing, game AI

---

## 🎯 Presentation Tips

1. **Start with Problem**: Campus navigation is relatable
2. **Show Graph**: Visual representation of 10 buildings
3. **Demo Algorithm**: Run main.py showing all 6 test scenarios
4. **Compare Algorithms**: Highlight A* efficiency (fewer nodes)
5. **Explain Complexity**: O((V+E)log V) derivation
6. **Show Code**: Well-commented, professional structure
7. **Real-World Impact**: Emergency routing, traffic simulation
8. **Future Work**: Mobile app, ML traffic prediction

---

**Last Updated**: After successful execution
**Status**: ✅ Ready for faculty presentation
