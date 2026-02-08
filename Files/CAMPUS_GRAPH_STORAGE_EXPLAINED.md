# CAMPUS GRAPH STORAGE: COMPLETE TECHNICAL BREAKDOWN

## 📋 TABLE OF CONTENTS
1. [Overview](#overview)
2. [Data Structure Architecture](#data-structure-architecture)
3. [Building Class (Vertex)](#building-class-vertex)
4. [Edge Class (Pathway)](#edge-class-pathway)
5. [CampusGraph Class (Adjacency List)](#campusgraph-class-adjacency-list)
6. [Graph Initialization Process](#graph-initialization-process)
7. [Memory Layout Visualization](#memory-layout-visualization)
8. [Adjacency List vs Matrix Comparison](#adjacency-list-vs-matrix-comparison)
9. [Operations and Time Complexities](#operations-and-time-complexities)
10. [Real Execution Example](#real-execution-example)

---

## 1. OVERVIEW

### What Is the Campus Graph?
The campus graph is a **weighted undirected graph** stored using an **adjacency list** data structure. It represents:
- **Vertices (Nodes)**: Campus buildings (10 buildings in our project)
- **Edges (Connections)**: Pathways connecting buildings (16 pathways)
- **Weights**: Distance in meters + congestion penalty

### Why Adjacency List?
For a **sparse graph** (few edges compared to possible edges):
- **Space efficient**: O(V + E) instead of O(V²)
- **Fast neighbor access**: O(degree) instead of O(V)
- **Perfect for Dijkstra/A***: Only iterate over actual connections

### File Location
**Source file**: `SmartCampusRoutePlanner/backend/algorithms/graph.py`  
**Initialization**: `SmartCampusRoutePlanner/backend/api.py` (lines 50-83)

---

## 2. DATA STRUCTURE ARCHITECTURE

### Three Core Components

```
┌──────────────────────────────────────────────────────────────┐
│                    CAMPUS GRAPH STRUCTURE                     │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  1. BUILDINGS (Dict[int, Building])                          │
│     ├── Key: Building ID (int)                               │
│     └── Value: Building object (name, coordinates, type)     │
│                                                               │
│  2. ADJACENCY LIST (Dict[int, List[Edge]])                   │
│     ├── Key: Building ID (int)                               │
│     └── Value: List of Edge objects to neighbors             │
│                                                               │
│  3. EDGE OBJECTS (in adjacency list values)                  │
│     ├── destination: Building object (where edge goes)       │
│     ├── distance: float (base distance in meters)            │
│     ├── congestion: float (0-100% traffic level)             │
│     └── accessible: bool (wheelchair accessible)             │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

### Python Data Structure Definition

```python
class CampusGraph:
    def __init__(self):
        # Building registry: building_id → Building object
        self.buildings: Dict[int, Building] = {}
        
        # Adjacency list: building_id → [edges to neighbors]
        self.adjacency_list: Dict[int, List[Edge]] = defaultdict(list)
```

---

## 3. BUILDING CLASS (VERTEX)

### Definition
Each building is a **vertex** in the graph. Buildings store identifying information but **NOT** the connections (edges are stored separately).

### Building Class Structure

```python
class Building:
    def __init__(self, id: int, name: str, x: float, y: float, building_type: str):
        self.id = id                    # Unique identifier (1-10)
        self.name = name                # "CSE Block", "Library", etc.
        self.x = x                      # X coordinate on campus map (meters)
        self.y = y                      # Y coordinate (meters)
        self.building_type = building_type  # "classroom", "facility", etc.
```

### Example Building Objects

```python
Building(1, "Main Gate", 0, 0, "junction")
Building(2, "Admin Office", 100, 50, "administrative")
Building(3, "CSE Block", 100, 0, "classroom")
Building(4, "Library", 250, 0, "facility")
Building(5, "Cafeteria", 250, 100, "facility")
Building(6, "ECE Block", 350, 100, "classroom")
Building(7, "Sports Complex", 400, 150, "facility")
Building(8, "Hostel Block A", 200, 250, "residential")
Building(9, "Medical Center", 280, 50, "facility")
Building(10, "Parking Area", 150, 0, "junction")
```

### Storage in Memory

Buildings are stored in a **dictionary** for O(1) lookup:

```python
campus.buildings = {
    1: Building(1, "Main Gate", ...),
    2: Building(2, "Admin Office", ...),
    3: Building(3, "CSE Block", ...),
    4: Building(4, "Library", ...),
    5: Building(5, "Cafeteria", ...),
    6: Building(6, "ECE Block", ...),
    7: Building(7, "Sports Complex", ...),
    8: Building(8, "Hostel Block A", ...),
    9: Building(9, "Medical Center", ...),
    10: Building(10, "Parking Area", ...),
}
```

**Key Properties:**
- Fast lookup by ID: `campus.buildings[3]` → CSE Block object
- Buildings are **hashable** (can be used as dict keys/set members)
- Buildings don't know their neighbors (that's the adjacency list's job)

---

## 4. EDGE CLASS (PATHWAY)

### Definition
Each edge represents a **pathway** between two buildings with weight information.

### Edge Class Structure

```python
class Edge:
    def __init__(self, destination: Building, distance: float, 
                 congestion: float = 0.0, accessible: bool = True):
        self.destination = destination  # Building object this edge points to
        self.distance = distance        # Base distance in meters (weight)
        self.congestion = congestion    # Current traffic 0-100%
        self.accessible = accessible    # Wheelchair accessible?
    
    def get_weight(self) -> float:
        """
        Calculate effective weight with congestion penalty
        Weight = Base Distance + (Distance × Congestion%)
        
        Example:
            distance=100m, congestion=30%
            penalty = 100 × 0.30 = 30m
            total = 100 + 30 = 130m
        """
        penalty = self.distance * (self.congestion / 100)
        return self.distance + penalty
```

### Example Edge Objects

```python
# From CSE Block (3) to Library (4): 150m, 20% congestion
Edge(
    destination=Building(4, "Library", ...),
    distance=150,
    congestion=20,
    accessible=True
)

# Effective weight: 150 + (150 × 0.20) = 180m
```

### Key Properties
- **Directional pointer**: Each edge points to ONE building (destination)
- **Weight is dynamic**: Congestion can change, affecting get_weight()
- **Stores destination object**: Direct reference to Building (not just ID)

---

## 5. CAMPUSGRAPH CLASS (ADJACENCY LIST)

### What is an Adjacency List?
An adjacency list maps each vertex to a **list of its neighbors**. For each building, we store a list of edges to all directly connected buildings.

### Adjacency List Structure

```python
campus.adjacency_list = {
    1: [Edge(Building(2), 80), Edge(Building(3), 100), Edge(Building(10), 150)],
    2: [Edge(Building(1), 80), Edge(Building(3), 120), Edge(Building(4), 200), ...],
    3: [Edge(Building(1), 100), Edge(Building(2), 120), Edge(Building(4), 150), ...],
    4: [Edge(Building(2), 200), Edge(Building(3), 150), Edge(Building(5), 180), ...],
    5: [Edge(Building(4), 180), Edge(Building(6), 200), Edge(Building(7), 320), ...],
    6: [Edge(Building(3), 250), Edge(Building(5), 200), Edge(Building(7), 280)],
    7: [Edge(Building(5), 320), Edge(Building(6), 280)],
    8: [Edge(Building(5), 160), Edge(Building(10), 200)],
    9: [Edge(Building(2), 220), Edge(Building(3), 280), Edge(Building(4), 180)],
    10: [Edge(Building(1), 150), Edge(Building(8), 200)],
}
```

### Visual Representation

```
Building 1 (Main Gate):
  ├─► Building 2 (Admin Office) - 80m
  ├─► Building 3 (CSE Block) - 100m
  └─► Building 10 (Parking Area) - 150m

Building 2 (Admin Office):
  ├─► Building 1 (Main Gate) - 80m
  ├─► Building 3 (CSE Block) - 120m
  ├─► Building 4 (Library) - 200m
  └─► Building 9 (Medical Center) - 220m

Building 3 (CSE Block):
  ├─► Building 1 (Main Gate) - 100m
  ├─► Building 2 (Admin Office) - 120m
  ├─► Building 4 (Library) - 150m
  ├─► Building 6 (ECE Block) - 250m
  └─► Building 9 (Medical Center) - 280m

... (continues for all 10 buildings)
```

### UNDIRECTED Graph Property

**Critical**: Since the graph is **undirected**, every pathway is stored **TWICE** (once in each direction):

```python
# Adding pathway between CSE Block (3) and Library (4):
campus.add_pathway(3, 4, 150)

# Result in adjacency list:
adjacency_list[3].append(Edge(Building(4), 150))  # 3 → 4
adjacency_list[4].append(Edge(Building(3), 150))  # 4 → 3
```

**Why store twice?**
- Fast neighbor lookup: O(1) to access building's neighbors
- Consistent algorithm implementation: No need to check both directions
- Memory tradeoff: 2× edge storage for O(1) access speed

---

## 6. GRAPH INITIALIZATION PROCESS

### Step-by-Step Initialization in `api.py`

```python
# Step 1: Create empty graph
campus = CampusGraph()
# Result: campus.buildings = {}, campus.adjacency_list = {}

# Step 2: Add all buildings (vertices)
campus.add_building(1, "Main Gate", 0, 0, "junction")
# Result: campus.buildings[1] = Building(1, "Main Gate", ...)
#         campus.adjacency_list[1] = [] (empty list)

campus.add_building(2, "Admin Office", 100, 50, "administrative")
# Result: campus.buildings[2] = Building(2, "Admin Office", ...)
#         campus.adjacency_list[2] = []

# ... (repeat for buildings 3-10)

# Step 3: Add pathways (edges) between buildings
campus.add_pathway(1, 2, 80)  # Main Gate ↔ Admin Office (80m)
# Result: 
#   adjacency_list[1].append(Edge(destination=buildings[2], distance=80))
#   adjacency_list[2].append(Edge(destination=buildings[1], distance=80))

campus.add_pathway(2, 3, 120)  # Admin Office ↔ CSE Block (120m)
# Result:
#   adjacency_list[2].append(Edge(destination=buildings[3], distance=120))
#   adjacency_list[3].append(Edge(destination=buildings[2], distance=120))

# ... (repeat for all 16 pathways)
```

### Complete Pathway List in api.py

```python
campus.add_pathway(1, 2, 80)      # Main Gate ↔ Admin Office
campus.add_pathway(2, 3, 120)     # Admin Office ↔ CSE Block
campus.add_pathway(3, 4, 150)     # CSE Block ↔ Library
campus.add_pathway(4, 5, 180)     # Library ↔ Cafeteria
campus.add_pathway(5, 6, 200)     # Cafeteria ↔ ECE Block
campus.add_pathway(1, 3, 100)     # Main Gate ↔ CSE Block
campus.add_pathway(2, 4, 200)     # Admin Office ↔ Library
campus.add_pathway(3, 6, 250)     # CSE Block ↔ ECE Block
campus.add_pathway(1, 10, 150)    # Main Gate ↔ Parking Area
campus.add_pathway(10, 8, 200)    # Parking Area ↔ Hostel Block A
campus.add_pathway(3, 9, 280)     # CSE Block ↔ Medical Center
campus.add_pathway(2, 9, 220)     # Admin Office ↔ Medical Center
campus.add_pathway(4, 9, 180)     # Library ↔ Medical Center
campus.add_pathway(5, 7, 320)     # Cafeteria ↔ Sports Complex
campus.add_pathway(6, 7, 280)     # ECE Block ↔ Sports Complex
campus.add_pathway(5, 8, 160)     # Cafeteria ↔ Hostel Block A
```

**Total**: 10 buildings, 16 pathways → 32 edges in adjacency list (16×2)

---

## 7. MEMORY LAYOUT VISUALIZATION

### Complete Memory Structure

```
┌─────────────────────────────────────────────────────────────────┐
│                       CAMPUS GRAPH MEMORY                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  campus.buildings (Dict[int, Building]):                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 1  → Building(id=1, name="Main Gate", x=0, y=0)         │  │
│  │ 2  → Building(id=2, name="Admin Office", x=100, y=50)   │  │
│  │ 3  → Building(id=3, name="CSE Block", x=100, y=0)       │  │
│  │ 4  → Building(id=4, name="Library", x=250, y=0)         │  │
│  │ 5  → Building(id=5, name="Cafeteria", x=250, y=100)     │  │
│  │ 6  → Building(id=6, name="ECE Block", x=350, y=100)     │  │
│  │ 7  → Building(id=7, name="Sports Complex", x=400, y=150)│  │
│  │ 8  → Building(id=8, name="Hostel Block A", x=200, y=250)│  │
│  │ 9  → Building(id=9, name="Medical Center", x=280, y=50) │  │
│  │ 10 → Building(id=10, name="Parking Area", x=150, y=0)   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  campus.adjacency_list (Dict[int, List[Edge]]):                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 1  → [Edge(→2, 80m), Edge(→3, 100m), Edge(→10, 150m)]   │  │
│  │ 2  → [Edge(→1, 80m), Edge(→3, 120m), Edge(→4, 200m),    │  │
│  │       Edge(→9, 220m)]                                     │  │
│  │ 3  → [Edge(→1, 100m), Edge(→2, 120m), Edge(→4, 150m),   │  │
│  │       Edge(→6, 250m), Edge(→9, 280m)]                    │  │
│  │ 4  → [Edge(→2, 200m), Edge(→3, 150m), Edge(→5, 180m),   │  │
│  │       Edge(→9, 180m)]                                     │  │
│  │ 5  → [Edge(→4, 180m), Edge(→6, 200m), Edge(→7, 320m),   │  │
│  │       Edge(→8, 160m)]                                     │  │
│  │ 6  → [Edge(→3, 250m), Edge(→5, 200m), Edge(→7, 280m)]   │  │
│  │ 7  → [Edge(→5, 320m), Edge(→6, 280m)]                    │  │
│  │ 8  → [Edge(→5, 160m), Edge(→10, 200m)]                   │  │
│  │ 9  → [Edge(→2, 220m), Edge(→3, 280m), Edge(→4, 180m)]   │  │
│  │ 10 → [Edge(→1, 150m), Edge(→8, 200m)]                    │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Memory Size Calculation

```
Buildings Storage:
  - 10 buildings × ~100 bytes = 1 KB

Adjacency List Storage:
  - 32 edges (16 pathways × 2) × ~50 bytes = 1.6 KB
  - 10 dict entries × ~20 bytes = 0.2 KB
  - Total: ~1.8 KB

Total Graph Memory: ~2.8 KB
```

---

## 8. ADJACENCY LIST vs MATRIX COMPARISON

### Adjacency Matrix (Alternative Approach)

What if we used an **adjacency matrix** instead?

```python
# Matrix representation (10×10 for 10 buildings):
matrix = [
    [0,   80,  100, 0,   0,   0,   0,   0,   0,   150],  # Building 1
    [80,  0,   120, 200, 0,   0,   0,   0,   220, 0  ],  # Building 2
    [100, 120, 0,   150, 0,   250, 0,   0,   280, 0  ],  # Building 3
    [0,   200, 150, 0,   180, 0,   0,   0,   180, 0  ],  # Building 4
    [0,   0,   0,   180, 0,   200, 320, 160, 0,   0  ],  # Building 5
    [0,   0,   250, 0,   200, 0,   280, 0,   0,   0  ],  # Building 6
    [0,   0,   0,   0,   320, 280, 0,   0,   0,   0  ],  # Building 7
    [0,   0,   0,   0,   160, 0,   0,   0,   0,   200],  # Building 8
    [0,   220, 280, 180, 0,   0,   0,   0,   0,   0  ],  # Building 9
    [150, 0,   0,   0,   0,   0,   0,   200, 0,   0  ],  # Building 10
]
```

### Comparison Table

| Feature | Adjacency List | Adjacency Matrix |
|---------|---------------|------------------|
| **Space Complexity** | O(V + E) = O(10 + 32) = 42 units | O(V²) = O(10²) = 100 units |
| **Memory Usage** | ~2.8 KB | ~8 KB (100 cells × 8 bytes) |
| **Memory Savings** | ✅ **65% less memory** | ❌ Wastes space on non-edges |
| **Get neighbors** | O(degree) = O(3.2 avg) | O(V) = O(10) **always** |
| **Check if edge exists** | O(degree) = O(3.2 avg) | O(1) **constant** |
| **Add edge** | O(1) | O(1) |
| **Best for** | ✅ **Sparse graphs** (few edges) | Dense graphs (many edges) |

### Why Adjacency List Wins for Campus Graph

```
Our graph: 10 buildings, 16 pathways
Max possible pathways: (10 × 9) / 2 = 45 pathways
Graph density: 16 / 45 = 35.6% (SPARSE!)

Adjacency List:
  - Only stores 32 edges (16 pathways × 2)
  - Wastes 0 memory on non-edges
  - Fast iteration over neighbors

Adjacency Matrix:
  - Stores 100 cells (10×10)
  - 84 cells are empty/zeros (WASTED)
  - Must check all 10 cells to find neighbors
```

**Conclusion**: For sparse graphs like campus maps, **adjacency list is 65% more memory efficient**.

---

## 9. OPERATIONS AND TIME COMPLEXITIES

### Common Graph Operations

```python
# ============================================================
# OPERATION 1: Get neighbors of a building
# ============================================================
neighbors = campus.get_neighbors(3)  # Get CSE Block's neighbors
# Returns: [Edge(→1), Edge(→2), Edge(→4), Edge(→6), Edge(→9)]
# Time: O(1) - direct dictionary access
# Space: O(degree) - returns list of edges

# ============================================================
# OPERATION 2: Check if pathway exists
# ============================================================
has_edge = campus.has_edge(3, 4)  # CSE Block to Library?
# Time: O(degree of building 3) = O(5)
# Space: O(1)

# ============================================================
# OPERATION 3: Update congestion (real-time)
# ============================================================
campus.update_congestion(3, 4, 50)  # Set 50% congestion
# Updates BOTH directions (3→4 and 4→3)
# Time: O(degree) - must find edge in list
# Space: O(1)

# ============================================================
# OPERATION 4: Add new pathway
# ============================================================
campus.add_pathway(7, 9, 150)  # Sports Complex ↔ Medical Center
# Adds edge in BOTH directions
# Time: O(1) amortized (list append)
# Space: O(1)

# ============================================================
# OPERATION 5: Get building by ID
# ============================================================
building = campus.get_building(3)  # Get CSE Block object
# Time: O(1) - dictionary lookup
# Space: O(1)

# ============================================================
# OPERATION 6: Count edges in graph
# ============================================================
edge_count = campus.get_edge_count()
# Sums all adjacency list lengths, divides by 2
# Time: O(V) - iterate all vertices
# Space: O(1)
```

### Algorithm Performance

```python
# ============================================================
# DIJKSTRA'S ALGORITHM with Adjacency List
# ============================================================
# Time: O((V + E) log V)
#     = O((10 + 32) log 10)
#     = O(42 × 3.32)
#     = O(140) operations

# With Adjacency Matrix:
# Time: O(V² log V) = O(100 × 3.32) = O(332) operations
# Adjacency List is 2.4× FASTER!
# ============================================================

# ============================================================
# DFS TRAVERSAL with Adjacency List
# ============================================================
# Time: O(V + E) = O(10 + 32) = O(42)
# Visits each vertex once, each edge once

# With Adjacency Matrix:
# Time: O(V²) = O(100)
# Must check all V² cells even if no edge exists
# Adjacency List is 2.4× FASTER!
# ============================================================
```

---

## 10. REAL EXECUTION EXAMPLE

### Scenario: Find Route from CSE Block (3) to Sports Complex (7)

#### Step 1: Access starting building

```python
start = campus.get_building(3)  # CSE Block
# Time: O(1)
# Result: Building(id=3, name="CSE Block", x=100, y=0)
```

#### Step 2: Get all neighbors of CSE Block

```python
neighbors = campus.get_neighbors(3)
# Time: O(1) - dictionary access
# Result: [
#     Edge(destination=Building(1), distance=100),
#     Edge(destination=Building(2), distance=120),
#     Edge(destination=Building(4), distance=150),
#     Edge(destination=Building(6), distance=250),
#     Edge(destination=Building(9), distance=280),
# ]
```

#### Step 3: Dijkstra's algorithm explores neighbors

```python
for edge in neighbors:
    neighbor_id = edge.destination.id
    weight = edge.get_weight()  # Distance + congestion
    
    if neighbor_id == 1:  # Main Gate
        # Check weight: 100m + (100 × 0%) = 100m
    elif neighbor_id == 2:  # Admin Office
        # Check weight: 120m + (120 × 0%) = 120m
    # ... continue exploring
```

#### Step 4: Algorithm continues until reaching destination

```python
# Dijkstra explores:
# CSE (3) → ECE (6) [250m]
# ECE (6) → Sports Complex (7) [280m]
# Total: 530m

# Path found: 3 → 6 → 7
# Buildings: CSE Block → ECE Block → Sports Complex
```

### Graph Access Pattern

```
User Request: Find route from CSE (3) to Sports (7)
                    ↓
            CampusGraph.get_building(3)
                    ↓
            Building(3, "CSE Block", ...)
                    ↓
         CampusGraph.get_neighbors(3)
                    ↓
    [Edge(→1), Edge(→2), Edge(→4), Edge(→6), Edge(→9)]
                    ↓
         Iterate edges, check weights
                    ↓
           Explore: CSE → ECE Block
                    ↓
         CampusGraph.get_neighbors(6)
                    ↓
    [Edge(→3), Edge(→5), Edge(→7)]
                    ↓
         Explore: ECE → Sports Complex
                    ↓
              Path found: 3 → 6 → 7
```

---

## 📝 SUMMARY FOR PRESENTATION

### Key Points to Explain

1. **Data Structure**: Adjacency list (dictionary mapping building IDs to edge lists)
2. **Components**:
   - `buildings` dict: ID → Building object (name, coordinates)
   - `adjacency_list` dict: ID → List[Edge] (neighbors)
   - Edge objects: destination, distance, congestion

3. **Undirected Graph**: Every pathway stored twice (A→B and B→A)
4. **Memory Efficiency**: O(V+E) = 42 units vs O(V²) = 100 units (65% savings!)
5. **Performance**: O(degree) neighbor access, perfect for Dijkstra/A*

### Visual Campus Map

```
         Main Gate (1)
        /     |      \
      80m   100m    150m
      /       |        \
Admin (2)  CSE (3)   Parking (10)
   |      /  |  \         |
  220m  120m |  250m    200m
   |    /    |    \       |
Medical (9) Library (4)  Hostel (8)
   |   280m  |  \  180m  /  160m
  180m |   150m  \    / /
   |    \    |    \  / /
Library   CSE   Cafeteria (5)
                /    |    \
             200m  320m  180m (to 4)
              /      |      \
          ECE (6)    |    Hostel (8)
             \      /
            280m  320m
               \ /
          Sports (7)
```

### Code Example to Show Faculty

```python
# Show how graph is stored:
print("Buildings:", campus.buildings.keys())
# Output: dict_keys([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])

print("CSE Block neighbors:")
for edge in campus.get_neighbors(3):
    print(f"  → {edge.destination.name}: {edge.distance}m")
# Output:
#   → Main Gate: 100m
#   → Admin Office: 120m
#   → Library: 150m
#   → ECE Block: 250m
#   → Medical Center: 280m
```

---

## ✅ COMPLETED

You now have complete understanding of:
- How buildings are stored in `buildings` dictionary
- How pathways are stored in `adjacency_list` dictionary
- How edges store destination building + weight
- Why adjacency list is better than matrix (65% memory savings)
- How graph initialization works in api.py
- Time complexities for all operations
- Real memory layout with all 10 buildings and 16 pathways

**Ready for faculty demonstration!** 🎓
