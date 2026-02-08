# 🔍 DFS Network Resilience Analysis - Deep Dive

## How DFS Calculates Network Resilience Score and Detects Blocked Pathways

---

## 📋 Table of Contents
1. [Overview: What Happens Behind the Scenes](#overview)
2. [Step 1: Blocked Pathway Detection](#step-1-blocked-pathway-detection)
3. [Step 2: Creating Temporary Graph](#step-2-creating-temporary-graph)
4. [Step 3: DFS Connectivity Check](#step-3-dfs-connectivity-check)
5. [Step 4: Resilience Score Calculation](#step-4-resilience-score-calculation)
6. [DFS Implementation: Stack vs Recursion](#dfs-implementation)
7. [Complete Flow Example](#complete-flow-example)

---

## Overview

When you request **Network Resilience Analysis**, here's the complete backend flow:

```
Frontend Request
      ↓
API Endpoint (/api/analysis/network-resilience)
      ↓
analyze_network_resilience() function
      ↓
┌─────────────────────────────────────────┐
│ Step 1: Get Blocked Pathways           │ ← Uses PathwayBlockManager
│ Step 2: Create Temporary Graph         │ ← Removes blocked edges
│ Step 3: Run DFS Connectivity Analysis  │ ← Uses recursive DFS
│ Step 4: Calculate Resilience Score     │ ← Math formulas
│ Step 5: Identify Critical Buildings    │ ← Hub analysis
└─────────────────────────────────────────┘
      ↓
JSON Response to Frontend
```

---

## Step 1: Blocked Pathway Detection

### Code Location
**File**: `SmartCampusRoutePlanner/backend/analysis_api.py`  
**Function**: `_get_blocked_edges()`

### 💾 Where Blocked Pathways Are Stored

**JSON File Location**:
```
SmartCampusRoutePlanner/backend/data/blocked_pathways.json
```

**Full Path**:
```
E:\RVCE\IS II YEAR\RV - 3rd SEM\PROJECTS\DSA PART B\
└── SmartCampusRoutePlanner/
    └── backend/
        └── data/
            └── blocked_pathways.json  ← BLOCKED PATHWAYS STORED HERE
```

### 📝 JSON File Format

**Example Content** (when Cafeteria ↔ Hostel is blocked):

```json
{
  "5-8": {
    "pathway_id": "5-8",
    "building1_id": 5,
    "building2_id": 8,
    "reason": "Construction",
    "blocked_by": "admin",
    "blocked_at": "2026-02-09T01:38:14.858870",
    "expected_unblock": "2026-02-09T20:08:14.502Z",
    "unblock_time": null,
    "notes": "Cafeteria renovation"
  }
}
```

**JSON Structure Explained**:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `pathway_id` | string | Normalized ID (smaller-larger) | `"5-8"` |
| `building1_id` | int | First building ID (smaller) | `5` (Cafeteria) |
| `building2_id` | int | Second building ID (larger) | `8` (Hostel) |
| `reason` | string | Why blocked | `"Construction"`, `"Maintenance"`, `"Safety"` |
| `blocked_by` | string | Who blocked it | `"admin"`, `"facilities director"` |
| `blocked_at` | ISO datetime | When blocked | `"2026-02-09T01:38:14.858870"` |
| `expected_unblock` | ISO datetime | Expected reopen time | `"2026-02-09T20:08:14.502Z"` |
| `unblock_time` | ISO datetime | Actual unblock time (null if still blocked) | `null` |
| `notes` | string | Additional info | `"Cafeteria renovation"` |

**Multiple Blocked Pathways**:

```json
{
  "3-6": {
    "pathway_id": "3-6",
    "building1_id": 3,
    "building2_id": 6,
    "reason": "Maintenance",
    "blocked_by": "admin",
    "blocked_at": "2026-02-09T08:00:00.000000",
    "expected_unblock": "2026-02-09T18:00:00.000Z",
    "unblock_time": null,
    "notes": "Pathway repair"
  },
  "5-8": {
    "pathway_id": "5-8",
    "building1_id": 5,
    "building2_id": 8,
    "reason": "Construction",
    "blocked_by": "admin",
    "blocked_at": "2026-02-09T01:38:14.858870",
    "expected_unblock": "2026-02-09T20:08:14.502Z",
    "unblock_time": null,
    "notes": "Cafeteria renovation"
  }
}
```

### 🔧 PathwayBlockManager: How It Works

**Class Location**: `SmartCampusRoutePlanner/backend/pathway_manager.py`

**Key Methods**:

1. **`__init__(data_dir="data")`**
   - Creates `data/` directory if missing
   - Sets `blocked_file` path to `data/blocked_pathways.json`
   - Calls `_load_blocked_pathways()` on startup

2. **`_load_blocked_pathways()`**
   - Reads `blocked_pathways.json` file
   - Parses JSON into Python dictionary
   - Converts to `BlockedPathway` objects

3. **`block_pathway(building1, building2, reason, ...)`**
   - Creates normalized pathway ID: `"5-8"` (always smaller-larger)
   - Adds to in-memory dictionary
   - Calls `_save_blocked_pathways()` to persist

4. **`_save_blocked_pathways()`**
   - Converts dictionary to JSON format
   - Writes to `blocked_pathways.json` file
   - Uses `indent=2` for readable formatting

5. **`is_pathway_blocked(building1, building2)`**
   - Normalizes IDs to `"min-max"` format
   - Checks if pathway exists in dictionary
   - Returns `True` or `False`

### 📖 Code Example: How PathwayBlockManager Uses JSON

```python
class PathwayBlockManager:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # File path: data/blocked_pathways.json
        self.blocked_file = self.data_dir / "blocked_pathways.json"
        self.blocked_pathways: Dict[str, BlockedPathway] = {}
        
        # Load existing blocked pathways from JSON
        self._load_blocked_pathways()
    
    def _load_blocked_pathways(self):
        """Load blocked pathways from JSON file."""
        if self.blocked_file.exists():
            try:
                # READ JSON FILE
                with open(self.blocked_file, 'r') as f:
                    data = json.load(f)  # Parse JSON
                    
                    # Convert JSON to Python objects
                    for pathway_id, pathway_data in data.items():
                        self.blocked_pathways[pathway_id] = BlockedPathway(**pathway_data)
                
                print(f"[OK] Loaded {len(self.blocked_pathways)} blocked pathways")
            except Exception as e:
                print(f"[ERROR] Failed to load blocked pathways: {e}")
                self.blocked_pathways = {}
        else:
            self.blocked_pathways = {}  # No file yet, start empty
    
    def _save_blocked_pathways(self):
        """Save blocked pathways to JSON file."""
        try:
            # Convert Python objects to JSON format
            data = {
                pathway_id: asdict(pathway)  # Convert dataclass to dict
                for pathway_id, pathway in self.blocked_pathways.items()
            }
            
            # WRITE JSON FILE
            with open(self.blocked_file, 'w') as f:
                json.dump(data, f, indent=2)  # Pretty format with indent
        except Exception as e:
            print(f"[ERROR] Failed to save blocked pathways: {e}")
    
    def _normalize_pathway(self, building1_id: int, building2_id: int) -> str:
        """
        Create normalized pathway ID (sorted order).
        Both (5,8) and (8,5) map to "5-8"
        """
        b1, b2 = sorted([building1_id, building2_id])
        return f"{b1}-{b2}"
    
    def is_pathway_blocked(self, building1_id: int, building2_id: int) -> bool:
        """Check if pathway is currently blocked."""
        pathway_id = self._normalize_pathway(building1_id, building2_id)
        return pathway_id in self.blocked_pathways
```

### 🔄 Complete Flow: Blocking a Pathway

**When admin blocks Cafeteria ↔ Hostel**:

```
1. Frontend sends POST request:
   /api/admin/block-pathway
   Body: {
     "building1": 5,
     "building2": 8,
     "reason": "Construction",
     ...
   }

2. Backend API calls:
   pathway_manager.block_pathway(5, 8, "Construction", ...)

3. PathwayBlockManager:
   ├─ Normalizes: (5, 8) → "5-8"
   ├─ Creates BlockedPathway object
   ├─ Adds to self.blocked_pathways["5-8"]
   └─ Calls _save_blocked_pathways()

4. _save_blocked_pathways() writes to file:
   data/blocked_pathways.json
   {
     "5-8": {
       "pathway_id": "5-8",
       "building1_id": 5,
       "building2_id": 8,
       ...
     }
   }

5. File persisted on disk!
   Next server restart will load this automatically.
```

### 🔍 How DFS Gets Blocked Pathways

```python
# In analyze_network_resilience():

# Step 1: Get blocked edges from PathwayBlockManager
blocked_edges = _get_blocked_edges(campus, pathway_manager)

# Step 2: _get_blocked_edges() implementation:
def _get_blocked_edges(campus, pathway_manager):
    blocked_edges = []
    
    # Loop through all edges
    for building_id in campus.adjacency_list:
        for edge in campus.adjacency_list[building_id]:
            dest_id = edge.destination.id
            
            # ASK PathwayBlockManager: Is this blocked?
            if pathway_manager.is_pathway_blocked(building_id, dest_id):
                # ↑ This checks the JSON-loaded dictionary!
                
                edge_tuple = tuple(sorted([building_id, dest_id]))
                if edge_tuple not in blocked_edges:
                    blocked_edges.append(edge_tuple)
    
    return blocked_edges  # Example: [(5, 8)]
```

### 🎓 Key Points for Presentation

**Q: "Where are blocked pathways stored?"**  
**A**: "In `data/blocked_pathways.json` file. It's a JSON file that persists blocked pathway data including pathway IDs, reason for blocking, who blocked it, timestamps, and notes. The PathwayBlockManager class loads this on server startup and saves changes whenever pathways are blocked or unblocked."

**Q: "What format is the JSON?"**  
**A**: "Each blocked pathway is stored as a key-value pair. The key is a normalized pathway ID like '5-8' (always smaller ID first), and the value is an object with fields: `pathway_id`, `building1_id`, `building2_id`, `reason`, `blocked_by`, `blocked_at`, `expected_unblock`, `unblock_time`, and `notes`."

**Q: "Why normalize to smaller-larger format?"**  
**A**: "Because pathways are bidirectional. Blocking building 5→8 is the same as blocking 8→5. By always storing as '5-8' (smaller first), we avoid duplicate entries and ensure consistent lookups regardless of which direction the pathway is checked."

### How It Works

```python
def _get_blocked_edges(campus: CampusGraph, pathway_manager) -> List[Tuple[int, int]]:
    """
    Scan through ALL edges in the graph and ask PathwayBlockManager:
    "Is this pathway currently blocked?"
    """
    blocked_edges = []
    
    # Loop through every building
    for building_id in campus.adjacency_list:
        # Loop through every edge from this building
        for edge in campus.adjacency_list[building_id]:
            destination_id = edge.destination.id
            
            # ASK: Is pathway building_id ↔ destination_id blocked?
            if pathway_manager.is_pathway_blocked(building_id, destination_id):
                # Store as SORTED tuple to avoid duplicates
                # (5, 8) and (8, 5) are the same pathway!
                edge_tuple = tuple(sorted([building_id, destination_id]))
                
                if edge_tuple not in blocked_edges:
                    blocked_edges.append(edge_tuple)
    
    return blocked_edges  # Example: [(5, 8), (3, 6)]
```

### Example Output

If you blocked **Cafeteria ↔ Hostel** pathway:

```python
blocked_edges = [(5, 8)]  # Building IDs sorted: (5, 8)
```

**Why sorted tuples?**  
Because pathways are bidirectional. Without sorting:
- You'd get both `(5, 8)` and `(8, 5)` → incorrectly counted as 2 pathways!
- With sorting: Both become `(5, 8)` → correctly counted as 1 pathway

---

## Step 2: Creating Temporary Graph

### Code Location
**File**: `SmartCampusRoutePlanner/backend/analysis_api.py`  
**Function**: `_create_temp_graph_without_blocked()`

### Why Create a Temporary Graph?

**Problem**: We can't modify the original campus graph (other functions use it!)  
**Solution**: Create a copy WITHOUT blocked pathways, analyze the copy

### How It Works

```python
def _create_temp_graph_without_blocked(campus: CampusGraph, pathway_manager) -> CampusGraph:
    """
    Create a snapshot of campus with blocked pathways removed.
    This is what DFS will actually traverse.
    """
    # Create brand new empty graph
    temp_campus = CampusGraph()
    
    # STEP 1: Copy all buildings (nodes stay the same)
    for building_id, building in campus.buildings.items():
        temp_campus.buildings[building_id] = building
    
    # STEP 2: Copy ONLY non-blocked edges
    for building_id in campus.adjacency_list:
        temp_campus.adjacency_list[building_id] = []  # Start empty
        
        for edge in campus.adjacency_list[building_id]:
            destination_id = edge.destination.id
            
            # Check: Is this edge currently blocked?
            if not pathway_manager.is_pathway_blocked(building_id, destination_id):
                # Not blocked → Add to temp graph
                temp_campus.adjacency_list[building_id].append(edge)
            # Blocked → Skip (don't add)
    
    return temp_campus  # Graph without blocked pathways
```

### Visual Example

**Original Graph** (all pathways):
```
Main Gate ─── Admin ─── CSE
    │          │         │
    │          │         │
Parking    Library   ECE ─── Sports
    │          │         │       │
    │          │         │       │
Hostel ────Cafeteria──────────Sports
```

**After Blocking Cafeteria ↔ Hostel** (temporary graph):
```
Main Gate ─── Admin ─── CSE
    │          │         │
    │          │         │
Parking    Library   ECE ─── Sports
    │          │         │       │
    │          │         │       │
Hostel    Cafeteria──────────Sports
   X  ← PATHWAY REMOVED!
```

---

## Step 3: DFS Connectivity Check

### Code Location
**File**: `SmartCampusRoutePlanner/backend/algorithms/bfs_dfs.py`  
**Class**: `DFSTraversal`  
**Method**: `is_connected()`

### DFS Algorithm: Recursive Implementation

Your project uses **recursive DFS** (not iterative with explicit stack). The **call stack** acts as the implicit stack!

### Complete DFS Code Walkthrough

```python
class DFSTraversal:
    def __init__(self, graph: CampusGraph):
        self.graph = graph
        self.visited = set()  # Track visited buildings
        self.traversal_order = []  # Record visit order
    
    def _dfs_recursive(self, vertex: int, parent: Optional[int] = None):
        """
        RECURSIVE DFS - THE CALL STACK IS YOUR STACK!
        
        This function calls itself for each neighbor,
        building up a stack of function calls.
        """
        # Mark current building as visited
        self.visited.add(vertex)
        self.traversal_order.append(vertex)
        
        # Get all neighbors of current building
        neighbors = self.graph.get_neighbors(vertex)
        
        # EXPLORE EACH NEIGHBOR RECURSIVELY
        for edge in neighbors:
            neighbor_id = edge.destination.id
            
            if neighbor_id not in self.visited:
                # RECURSIVE CALL - goes deep before backtracking
                self._dfs_recursive(neighbor_id, parent=vertex)
        
        # When all neighbors explored, function returns (backtracking)
    
    def is_connected(self) -> bool:
        """
        Check if entire campus is connected.
        Returns True if you can reach ALL buildings from any starting point.
        """
        if not self.graph.buildings:
            return True  # Empty graph is trivially connected
        
        # Pick any building as starting point (we use first one)
        start_building = next(iter(self.graph.buildings.keys()))
        
        # Clear previous state
        self.visited.clear()
        self.traversal_order.clear()
        
        # Start DFS traversal from starting building
        self._dfs_recursive(start_building)
        
        # If DFS visited ALL buildings → graph is connected!
        return len(self.visited) == len(self.graph.buildings)
```

### DFS Execution Example (With Blocked Pathway)

**Scenario**: Cafeteria ↔ Hostel pathway blocked

**Graph State** (temporary graph without blocked edge):
```
Buildings: [1:Main Gate, 2:Admin, 3:CSE, 5:Cafeteria, 8:Hostel, 10:Parking]
Adjacency List:
1 (Main Gate):    [2, 3, 10]
2 (Admin):        [1, 3, 5]
3 (CSE):          [1, 2]
5 (Cafeteria):    [2]          ← Note: 8 (Hostel) missing!
8 (Hostel):       [10]         ← Note: 5 (Cafeteria) missing!
10 (Parking):     [1, 8]
```

**DFS Execution** (starting from building 1):

```
Call Stack Visualization:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Step 1: Start at Main Gate (1)
├─ visited = {1}
├─ neighbors = [2, 3, 10]
└─ Recurse on neighbor 2 (Admin)
   │
   Step 2: At Admin (2)
   ├─ visited = {1, 2}
   ├─ neighbors = [1, 3, 5]
   ├─ Skip 1 (already visited)
   └─ Recurse on neighbor 3 (CSE)
      │
      Step 3: At CSE (3)
      ├─ visited = {1, 2, 3}
      ├─ neighbors = [1, 2]
      ├─ Skip 1, 2 (already visited)
      └─ No unvisited neighbors, BACKTRACK to Admin
   │
   Step 4: Back at Admin (2)
   └─ Recurse on neighbor 5 (Cafeteria)
      │
      Step 5: At Cafeteria (5)
      ├─ visited = {1, 2, 3, 5}
      ├─ neighbors = [2]  ← BLOCKED: No path to Hostel (8)!
      ├─ Skip 2 (already visited)
      └─ No unvisited neighbors, BACKTRACK to Admin
   │
   Step 6: Back at Admin (2)
   └─ All neighbors explored, BACKTRACK to Main Gate

Step 7: Back at Main Gate (1)
└─ Recurse on neighbor 10 (Parking)
   │
   Step 8: At Parking (10)
   ├─ visited = {1, 2, 3, 5, 10}
   ├─ neighbors = [1, 8]
   ├─ Skip 1 (already visited)
   └─ Recurse on neighbor 8 (Hostel)
      │
      Step 9: At Hostel (8)
      ├─ visited = {1, 2, 3, 5, 8, 10}
      ├─ neighbors = [10]
      ├─ Skip 10 (already visited)
      └─ BACKTRACK to Parking
   │
   └─ BACKTRACK to Main Gate

Step 10: DFS Complete
Result: visited = {1, 2, 3, 5, 8, 10}
Total buildings = 6
6 == 6 → TRUE (Still connected via Parking→Hostel alternate route!)
```

### Key Observation

Even with **Cafeteria ↔ Hostel** blocked, campus remains connected because:
- Hostel reachable via: `Main Gate → Parking → Hostel`
- Cafeteria reachable via: `Main Gate → Admin → Cafeteria`

This is why resilience score is **reduced** but not **zero**!

---

## Step 4: Resilience Score Calculation

### Code Location
**File**: `SmartCampusRoutePlanner/backend/analysis_api.py`  
**Function**: `analyze_network_resilience()`  
**Lines**: 267-285

### 🔢 EXACT FORMULAS (From Code)

```python
# ═══════════════════════════════════════════════════════════════
# STEP 1: Count Buildings and Pathways
# ═══════════════════════════════════════════════════════════════
total_buildings = len(campus.buildings)
# Example: 10 buildings

active_pathways = sum(len(edges) for edges in analysis_campus.adjacency_list.values()) // 2
# Example: 15 pathways (after removing 1 blocked pathway)
# Note: Divided by 2 because bidirectional edges counted twice

blocked_pathways = len(blocked_edges)
# Example: 1 blocked pathway

total_pathways = active_pathways + blocked_pathways
# Example: 15 + 1 = 16 total pathways


# ═══════════════════════════════════════════════════════════════
# STEP 2: Calculate Average Connections
# ═══════════════════════════════════════════════════════════════
avg_connections = (active_pathways * 2) / total_buildings if total_buildings > 0 else 0
# Example: (15 * 2) / 10 = 30 / 10 = 3.0 connections per building


# ═══════════════════════════════════════════════════════════════
# STEP 3: Calculate Maximum Possible Connections (Complete Graph)
# ═══════════════════════════════════════════════════════════════
max_possible_connections = (total_buildings * (total_buildings - 1)) / 2
# Example: (10 * 9) / 2 = 45 pathways
# This is the formula for a complete graph where every building connects to every other building


# ═══════════════════════════════════════════════════════════════
# STEP 4: Calculate Connectivity Ratio (Percentage)
# ═══════════════════════════════════════════════════════════════
connectivity_ratio = (active_pathways / max_possible_connections * 100) if max_possible_connections > 0 else 0
# Example: (15 / 45) * 100 = 33.33%
# This tells us: "Current graph has 33.33% of connections compared to fully connected graph"


# ═══════════════════════════════════════════════════════════════
# STEP 5: Calculate Base Resilience Score (0-100)
# ═══════════════════════════════════════════════════════════════
base_resilience = min(100, connectivity_ratio * 2)
# Example: min(100, 33.33 * 2) = min(100, 66.67) = 66.67
# Multiplied by 2 to scale up to 0-100 range
# min() ensures score never exceeds 100


# ═══════════════════════════════════════════════════════════════
# STEP 6: Calculate Blockage Penalty (0-30 points)
# ═══════════════════════════════════════════════════════════════
blockage_penalty = (blocked_pathways / total_pathways * 30) if total_pathways > 0 else 0
# Example: (1 / 16) * 30 = 0.0625 * 30 = 1.875 points penalty
# Maximum penalty is 30 points (if all pathways blocked)


# ═══════════════════════════════════════════════════════════════
# STEP 7: Calculate Final Resilience Score
# ═══════════════════════════════════════════════════════════════
resilience_score = max(0, base_resilience - blockage_penalty)
# Example: max(0, 66.67 - 1.875) = max(0, 64.795) = 64.795
# max() ensures score never goes below 0
```

### 📊 Complete Example Calculation

**Scenario**: Campus with 10 buildings, 16 total pathways, 1 pathway blocked

| Step | Formula | Calculation | Result |
|------|---------|-------------|--------|
| 1 | `total_buildings` | Given | **10** |
| 2 | `active_pathways` | 16 - 1 (blocked) | **15** |
| 3 | `blocked_pathways` | Given | **1** |
| 4 | `total_pathways` | active + blocked | **16** |
| 5 | `avg_connections` | (15 × 2) ÷ 10 | **3.0** |
| 6 | `max_possible` | (10 × 9) ÷ 2 | **45** |
| 7 | `connectivity_ratio` | (15 ÷ 45) × 100 | **33.33%** |
| 8 | `base_resilience` | min(100, 33.33 × 2) | **66.67** |
| 9 | `blockage_penalty` | (1 ÷ 16) × 30 | **1.875** |
| 10 | **`resilience_score`** | **max(0, 66.67 - 1.875)** | **64.795/100** |

### 🎯 Concrete Example with Real Numbers

**Campus Configuration**:
- 10 buildings: Main Gate, Admin, CSE, Library, Cafeteria, ECE, Sports, Hostel, Medical, Parking
- 16 pathways originally
- **Admin blocks**: Cafeteria ↔ Hostel pathway

**Step-by-Step Calculation**:

```python
# Given values
total_buildings = 10
blocked_pathways = 1
active_pathways = 15  # 16 - 1 blocked

# Step 1: Maximum possible connections
max_possible = (10 * 9) / 2 = 45

# Step 2: Connectivity ratio
connectivity_ratio = (15 / 45) * 100 = 33.33%

# Step 3: Base resilience
base_resilience = min(100, 33.33 * 2) = 66.67

# Step 4: Blockage penalty
blockage_penalty = (1 / 16) * 30 = 1.875

# Step 5: Final score
resilience_score = max(0, 66.67 - 1.875) = 64.795
```

**Result**: **64.795 / 100** → **Medium Risk** (40-69 range)

### Why These Formulas?

**1. Why multiply connectivity_ratio by 2?**
> Most campus graphs have 20-40% connectivity compared to complete graphs. Multiplying by 2 scales this to a more meaningful 0-100 range.

**2. Why penalty capped at 30 points?**
> Blocking pathways should reduce score, but not dominate it. Even with many blockages, base connectivity matters more. 30 points is ~30% of max score.

**3. Why divide by 2 for bidirectional edges?**
> Pathways are bidirectional (A→B and B→A), so `adjacency_list` stores them twice. Dividing by 2 gives true pathway count.

**4. Why max_possible = n(n-1)/2?**
> This is the standard formula for a complete graph (every node connected to every other node). It's the theoretical maximum for comparison.

### Score Interpretation

| Score Range | Risk Level | Meaning |
|-------------|------------|---------|
| 70-100 | **Low Risk** | Strong network redundancy - multiple alternate routes |
| 40-69 | **Medium Risk** | Some vulnerabilities - limited alternate routes |
| 0-39 | **High Risk** | Critical dependency - few or no alternate routes |

### What Affects the Score?

1. **Pathway Density**: More pathways = higher base resilience
2. **Blocked Pathways**: Each blocked pathway reduces score by ~1-2 points
3. **Network Topology**: Hub-and-spoke networks score lower than mesh networks

---

## Step 5: Critical Infrastructure Identification

### How DFS Identifies Critical Buildings

```python
# Count connections for each building (using temp graph with blockages)
critical_infrastructure = []

for building_id in analysis_campus.buildings:
    # How many pathways does this building have?
    connections = len(analysis_campus.adjacency_list.get(building_id, []))
    
    # Buildings with 3+ connections are "hubs"
    if connections >= 3:
        if connections >= 4:
            risk_level = 'HIGH'  # Major hub
            reason = 'Major hub - failure would severely impact network'
        else:
            risk_level = 'MEDIUM'  # Important connector
            reason = 'Important connection point'
        
        critical_infrastructure.append({
            'building': campus.get_building(building_id).name,
            'connections': connections,
            'risk_level': risk_level,
            'reason': reason
        })
```

### Example Output

```json
{
  "critical_infrastructure": [
    {
      "building": "Cafeteria",
      "connections": 5,
      "risk_level": "HIGH",
      "reason": "Major hub - failure would severely impact network"
    },
    {
      "building": "CSE Block",
      "connections": 4,
      "risk_level": "HIGH",
      "reason": "Major hub - failure would severely impact network"
    },
    {
      "building": "Admin Office",
      "connections": 3,
      "risk_level": "MEDIUM",
      "reason": "Important connection point"
    }
  ]
}
```

**Why are these critical?**  
If **Cafeteria** (5 connections) goes offline, 5 pathways disappear → major connectivity loss!

---

## DFS Implementation: Stack vs Recursion

### Question: "Does DFS use a stack?"

**Answer**: YES! But it's **implicit**, not explicit.

### Two Ways to Implement DFS

#### 1. Recursive DFS (Your Project Uses This)

```python
def dfs_recursive(vertex):
    visited.add(vertex)
    
    for neighbor in graph.get_neighbors(vertex):
        if neighbor not in visited:
            dfs_recursive(neighbor)  # RECURSIVE CALL
```

**Stack Location**: **Call Stack** (system manages it automatically)

**How it works**:
- Each function call adds a frame to the call stack
- When function returns, frame is popped
- This is a stack! (Last In, First Out)

**Call Stack Example**:
```
dfs_recursive(1)  ← Bottom of stack
  → dfs_recursive(2)
    → dfs_recursive(3)  ← Top of stack
    ← returns
  ← returns
← returns
```

#### 2. Iterative DFS (Alternative, Not Used in Your Project)

```python
def dfs_iterative(start):
    stack = [start]  # EXPLICIT STACK
    visited = set()
    
    while stack:
        vertex = stack.pop()  # Pop from stack
        
        if vertex not in visited:
            visited.add(vertex)
            
            for neighbor in graph.get_neighbors(vertex):
                if neighbor not in visited:
                    stack.append(neighbor)  # Push to stack
```

**Stack Location**: **Explicit Python list** (you manage it manually)

### Comparison

| Aspect | Recursive DFS | Iterative DFS |
|--------|---------------|---------------|
| **Stack Type** | Call stack (implicit) | Python list (explicit) |
| **Code Simplicity** | Simpler, cleaner | More verbose |
| **Stack Overflow Risk** | Yes (deep graphs) | No (heap memory) |
| **Debugging** | Harder (stack traces) | Easier (visible stack) |
| **Memory** | Slightly more | Slightly less |
| **Your Project** | ✅ **Uses this** | ❌ Not used |

### Why Your Project Uses Recursive DFS

1. **Cleaner Code**: Recursive version is 5 lines vs 15 lines iterative
2. **Campus Graphs are Small**: 10-50 buildings won't overflow stack (would need 1000s)
3. **Educational**: Recursive DFS better demonstrates algorithm concept
4. **Standard Practice**: Most DFS implementations in textbooks use recursion

---

## Complete Flow Example

### Scenario: Admin blocks Cafeteria ↔ Hostel pathway

**Step-by-Step Backend Flow**:

```
┌──────────────────────────────────────────────────────────────┐
│ 1. Frontend → POST /api/admin/block-pathway                 │
│    Body: {"building1": 5, "building2": 8}                   │
└──────────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────────────────────────────────────────────┐
│ 2. PathwayBlockManager stores blockage in JSON             │
│    blocked_pathways.json: [(5, 8)]                          │
└──────────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────────────────────────────────────────────┐
│ 3. User clicks "Analyze Network Resilience" in frontend    │
│    Frontend → POST /api/analysis/network-resilience        │
└──────────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────────────────────────────────────────────┐
│ 4. Backend: analyze_network_resilience() called            │
│    ├─ _get_blocked_edges() → Returns [(5, 8)]              │
│    ├─ _create_temp_graph_without_blocked()                 │
│    │   → Creates graph copy WITHOUT edge 5↔8               │
│    └─ DFSTraversal(temp_graph)                             │
└──────────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────────────────────────────────────────────┐
│ 5. DFS Connectivity Check                                   │
│    ├─ Start at Building 1 (Main Gate)                      │
│    ├─ _dfs_recursive(1)                                     │
│    │   ├─ Visit 2 (Admin)                                  │
│    │   ├─ Visit 3 (CSE)                                    │
│    │   ├─ Visit 5 (Cafeteria) ← Can't reach 8 directly!   │
│    │   ├─ Visit 10 (Parking)                               │
│    │   └─ Visit 8 (Hostel) ← Reached via alternate route! │
│    └─ visited = {1,2,3,5,8,10} = 6 buildings               │
└──────────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────────────────────────────────────────────┐
│ 6. Resilience Calculation                                   │
│    ├─ Total pathways: 16                                   │
│    ├─ Active pathways: 15 (one blocked)                    │
│    ├─ Blocked pathways: 1                                  │
│    ├─ Connectivity ratio: 33.33%                           │
│    ├─ Base resilience: 66.67                               │
│    ├─ Blockage penalty: 1.875                              │
│    └─ Final score: 64.79 / 100                             │
└──────────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────────────────────────────────────────────┐
│ 7. Critical Infrastructure Analysis                         │
│    ├─ Count connections per building (in temp graph)       │
│    └─ Cafeteria: 4 connections → "HIGH RISK" hub           │
└──────────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────────────────────────────────────────────┐
│ 8. Backend → Frontend JSON Response                        │
│    {                                                        │
│      "resilience_score": 64.79,                            │
│      "is_connected": true,                                 │
│      "blocked_pathways": 1,                                │
│      "risk_assessment": "Medium Risk",                     │
│      "critical_infrastructure": [...]                      │
│    }                                                        │
└──────────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────────────────────────────────────────────┐
│ 9. Frontend displays results                                │
│    - Shows resilience score: 64.79/100                     │
│    - Displays warning: "1 pathway blocked"                 │
│    - Lists critical buildings                              │
│    - Shows risk level: "Medium Risk"                       │
└──────────────────────────────────────────────────────────────┘
```

---

## Key Takeaways for Presentation

### When Faculty Ask: "How does DFS detect blocked pathways?"

**Answer**:
> "DFS doesn't directly detect blockages. Instead, we use a **two-step process**:
> 
> 1. **Pre-processing**: PathwayBlockManager maintains a list of blocked pathways in JSON
> 2. **Graph Modification**: We create a temporary graph copy WITHOUT blocked edges
> 3. **DFS Analysis**: DFS runs on the modified graph, so it naturally avoids blocked pathways
> 
> It's like physically removing roads from a map before calculating routes!"

### When Faculty Ask: "Does your DFS use a stack?"

**Answer**:
> "Yes! We use **recursive DFS**, which uses the **call stack** implicitly. Each recursive call adds a frame to the system call stack. This is equivalent to manually pushing/popping from an explicit stack, but cleaner to code. The call stack handles the Last-In-First-Out behavior automatically."

### When Faculty Ask: "How is resilience score calculated?"

**Answer**:
> "The resilience score has two components:
> 
> 1. **Base Score** (0-100): Based on pathway density. More pathways = higher score.
>    - Formula: `min(100, (active_pathways / max_possible) * 200)`
> 
> 2. **Blockage Penalty** (0-30): Reduces score based on blocked pathways.
>    - Formula: `(blocked / total) * 30`
> 
> Final score = Base - Penalty. A score of 70+ means 'Low Risk', 40-69 is 'Medium Risk', below 40 is 'High Risk'."

### When Faculty Ask: "Why not use Union-Find instead of DFS?"

**Answer**:
> "Good question! Both can check connectivity, but DFS provides **additional information**:
> 
> - **DFS**: Gives traversal order, discovery times, finish times, can find articulation points
> - **Union-Find**: Only answers 'connected or not?'
> 
> For resilience analysis, we need the extra context DFS provides, like which buildings were visited first (proximity), and which buildings have high connectivity (hubs)."

---

## Summary Diagram

```
      RESILIENCE ANALYSIS PIPELINE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Input: Campus Graph + PathwayBlockManager
  │
  ├─► STEP 1: Detect Blocked Pathways
  │   Method: Query PathwayBlockManager
  │   Output: [(5, 8)]  ← List of blocked edge tuples
  │
  ├─► STEP 2: Create Modified Graph
  │   Method: Copy graph, remove blocked edges
  │   Output: Temp graph without (5↔8) connection
  │
  ├─► STEP 3: DFS Connectivity Check
  │   Method: Recursive DFS with call stack
  │   Output: visited = {1,2,3,5,8,10}
  │   Result: is_connected = True
  │
  ├─► STEP 4: Calculate Resilience
  │   Method: Math formulas (density + penalty)
  │   Output: Score = 64.79 / 100
  │
  └─► STEP 5: Identify Critical Buildings
      Method: Count connections per building
      Output: Cafeteria (4 conn) = HIGH RISK hub

Final Output: JSON with score, status, warnings
```

---

*Last Updated: February 2026*  
*For RVCE IS II Year - DSA Part B Project*
