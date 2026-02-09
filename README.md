# Smart Campus Route Planner

An intelligent campus navigation system using graph algorithms for optimal route finding.

[![Python Version](https://img.shields.io/badge/python-3.14.2-blue.svg)](https://www.python.org/downloads/)
[![Flask Version](https://img.shields.io/badge/flask-3.1.2-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Overview

A web-based route planning system that finds optimal paths between campus buildings using graph algorithms. Features real-time congestion updates, pathway management, and network analysis.

## Features

- **Route Planning**: Find shortest paths using Dijkstra or A* algorithms
- **Real-time Congestion**: Dynamic pathway congestion updates
- **Admin Panel**: Block/unblock pathways, manage congestion
- **Network Analysis**: BFS, DFS traversal and Union-Find connectivity
- **Accessibility Support**: Filter for accessible routes
- **Interactive UI**: Modern web interface with Bootstrap

## Technology Stack

**Backend**
- Python 3.14.2
- Flask 3.1.2 + Flask-CORS
- Graph algorithms (Dijkstra, A*, BFS, DFS, Union-Find)

**Frontend**
- HTML5, CSS3, JavaScript ES6+
- Bootstrap 5.3.0
- Responsive design

## Installation

1. **Clone repository**
```bash
git clone https://github.com/yourusername/smart-campus-route-planner.git
cd smart-campus-route-planner
```

2. **Create virtual environment**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Mac/Linux
```

3. **Install dependencies**
```bash
cd SmartCampusRoutePlanner
pip install -r requirements.txt
```

4. **Run backend server**
```bash
python backend/main.py
```

5. **Run frontend server** (new terminal)
```bash
cd SmartCampusRoutePlanner/frontend
python -m http.server 8000
```

6. **Access application**
- User Interface: http://localhost:8000
- Admin Panel: http://localhost:8000/admin.html
- API: http://localhost:5000/api

## Usage

### Finding Routes
1. Select start and destination buildings
2. Choose algorithm (Dijkstra/A*)
3. Optional: Enable "Accessible Routes Only"
4. Click "Find Route"

### Admin Operations
1. Update pathway congestion levels
2. Block/unblock pathways
3. Run network analysis (BFS/DFS)
4. Check connectivity status

## Project Structure

```
SmartCampusRoutePlanner/
 backend/
    main.py                 # Flask server
    api.py                  # API routes
    algorithms/
       graph.py            # Graph data structure
       dijkstra.py         # Dijkstra algorithm
       astar.py            # A* algorithm
       bfs_dfs.py          # BFS & DFS
       union_find.py       # Union-Find
    tests/                  # Unit tests
 frontend/
    index.html              # User interface
    admin.html              # Admin panel
    css/style.css
    js/
 requirements.txt
```

## Algorithms

| Algorithm | Purpose | Time Complexity |
|-----------|---------|-----------------|
| **Dijkstra** | Shortest path with congestion | O((V+E) log V) |
| **A*** | Fast pathfinding with heuristics | O((V+E) log V) |
| **BFS** | Level-by-level exploration | O(V+E) |
| **DFS** | Network resilience analysis | O(V+E) |
| **Union-Find** | Connectivity detection | O(E  α(V)) |

**A* Heuristic**: Manhattan distance = |x - x| + |y - y|

## API Endpoints

```
GET  /api/buildings                    # Get all buildings
POST /api/shortest-path                # Find route (Dijkstra/A*)
POST /api/pathway/update-congestion    # Update congestion
POST /api/admin/block-pathway          # Block pathway
POST /api/admin/unblock-pathway        # Unblock pathway
POST /api/analysis/bfs                 # Run BFS analysis
POST /api/analysis/dfs                 # Run DFS analysis
POST /api/analysis/union-find          # Check connectivity
GET  /api/admin/blocked-pathways       # Get blocked pathways
```

### Example Request

```bash
curl -X POST http://localhost:5000/api/shortest-path \
  -H "Content-Type: application/json" \
  -d '{
    "source": 3,
    "destination": 7,
    "algorithm": "dijkstra"
  }'
```

### Example Response

```json
{
  "distance": 530,
  "path": [3, 6, 7],
  "path_names": ["CSE Block", "ECE Block", "Sports Complex"],
  "algorithm": "dijkstra",
  "execution_time": 0.005
}
```

## Testing

Run tests:
```bash
cd SmartCampusRoutePlanner/backend
pytest tests/ -v
```

Run with coverage:
```bash
pytest tests/ --cov=algorithms
```

Test coverage: **98%** overall

## Project Statistics

- **Lines of Code**: ~5,600
- **Algorithms**: 5 (Dijkstra, A*, BFS, DFS, Union-Find)
- **API Endpoints**: 9+
- **Campus Buildings**: 10
- **Pathways**: 16 bidirectional
- **Test Coverage**: 98%

## Documentation

Complete documentation available in Files/ directory:
- Algorithm explanations and comparisons
- Graph storage architecture
- A* heuristic details
- Technology stack overview
- BFS/DFS quickstart guides

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/NewFeature`)
3. Commit changes (`git commit -m 'Add NewFeature'`)
4. Push to branch (`git push origin feature/NewFeature`)
5. Open Pull Request

## License

MIT License - see [LICENSE](LICENSE) file

```
Copyright (c) 2026 Smart Campus Route Planner Contributors
```

## Quick Links

- **Repository**: [https://github.com/RaviRNaidu/smart-campus-route-planner](https://github.com/RaviRNaidu/DSA-PART-B.git)
- **Documentation**: See `Files/` directory
- **Issues**: https://github.com/RaviRNaidu/smart-campus-route-planner/issues

---

 Star this repository if you found it helpful!
