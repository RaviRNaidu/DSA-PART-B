# TOOLS AND TECHNOLOGIES - SMART CAMPUS ROUTE PLANNER

## 📋 COMPLETE TECHNOLOGY STACK DOCUMENTATION

---

## TABLE OF CONTENTS
1. [Project Overview](#project-overview)
2. [Backend Technologies](#backend-technologies)
3. [Frontend Technologies](#frontend-technologies)
4. [Development Environment](#development-environment)
5. [Python Dependencies](#python-dependencies)
6. [APIs and Protocols](#apis-and-protocols)
7. [Data Storage](#data-storage)
8. [Development Tools](#development-tools)
9. [Libraries and Frameworks Summary](#libraries-and-frameworks-summary)
10. [Installation Commands](#installation-commands)

---

## 1. PROJECT OVERVIEW

### Architecture Type
- **Full-Stack Web Application**
- **Client-Server Architecture** (Frontend ↔ Backend API)
- **RESTful API Design Pattern**

### Programming Languages Used
```
Backend:  Python 3.14.2
Frontend: HTML5, CSS3, JavaScript (ES6+)
Data:     JSON
```

---

## 2. BACKEND TECHNOLOGIES

### 2.1 Core Framework

#### **Flask 3.1.2**
- **Type**: Lightweight Python web framework
- **Purpose**: Backend REST API server
- **Usage in Project**:
  - Serving API endpoints for route planning
  - Handling HTTP requests (GET, POST)
  - JSON response serialization
  - Session management
  - Error handling
- **Key Features Used**:
  - Route decorators (`@app.route()`)
  - Request/Response objects
  - JSON serialization (`jsonify()`)
  - Debug mode for development
  - Built-in development server

**Installation**:
```bash
pip install flask
```

**Code Example from Project**:
```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/api/shortest-path', methods=['POST'])
def get_shortest_path():
    data = request.get_json()
    # Process route planning
    return jsonify(result)
```

---

### 2.2 Backend Extensions

#### **Flask-CORS 3.0.10**
- **Type**: Flask extension for Cross-Origin Resource Sharing
- **Purpose**: Enable frontend-backend communication across different ports
- **Usage in Project**:
  - Allow frontend (port 8000) to access backend API (port 5000)
  - Handle CORS preflight requests
  - Configure allowed origins and methods

**Installation**:
```bash
pip install flask-cors==3.0.10
```

**Code Example**:
```python
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
```

**Why Needed?**
```
Frontend: http://localhost:8000  (HTML/CSS/JS)
Backend:  http://localhost:5000  (Flask API)

Without CORS: Browser blocks requests (security policy)
With CORS:    Requests allowed, full functionality
```

---

### 2.3 Python Version

#### **Python 3.14.2**
- **Type**: Programming language runtime
- **Purpose**: Backend application execution
- **Features Used**:
  - Type hints (`Dict[int, List[Edge]]`)
  - F-strings for formatting
  - Dataclasses and modern syntax
  - Standard library modules
  - Object-oriented programming (Classes, inheritance)

**Standard Library Modules Used**:
```python
import sys          # System operations, path manipulation
import os           # File system operations
import json         # JSON parsing and serialization
import datetime     # Date/time handling for timestamps
import http.server  # Built-in HTTP server for frontend
import socketserver # Socket server for HTTP server
from pathlib import Path         # Modern file path operations
from typing import Dict, List    # Type annotations
from collections import defaultdict  # Default dictionaries
```

---

### 2.4 Data Science Libraries

#### **NumPy (Latest)**
- **Type**: Numerical computing library
- **Purpose**: Mathematical operations for graph algorithms
- **Usage in Project**:
  - Array operations for coordinates
  - Distance calculations (Euclidean distance for A*)
  - Matrix operations for graph representations
  - Performance optimization

**Installation**:
```bash
pip install numpy
```

**Code Usage**:
```python
import numpy as np

# Calculate Euclidean distance (heuristic for A*)
distance = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
```

---

#### **Pandas (Latest)**
- **Type**: Data analysis library
- **Purpose**: Data manipulation and analysis
- **Usage in Project**:
  - Analyzing graph statistics
  - Processing route data
  - Performance benchmarking results
  - Data export for reports

**Installation**:
```bash
pip install pandas
```

---

#### **Matplotlib (Latest)**
- **Type**: Data visualization library
- **Purpose**: Creating performance analysis graphs
- **Usage in Project**:
  - Plotting algorithm performance comparisons
  - Visualizing path optimization results
  - Creating charts for project documentation
  - Performance metric graphs

**Installation**:
```bash
pip install matplotlib
```

**Example Usage**:
```python
import matplotlib.pyplot as plt

# Plot algorithm comparison
algorithms = ['Dijkstra', 'A*', 'BFS']
times = [0.005, 0.003, 0.008]
plt.bar(algorithms, times)
plt.title('Algorithm Performance Comparison')
plt.show()
```

---

### 2.5 Development & Testing Tools

#### **Pytest 7.4.0**
- **Type**: Testing framework
- **Purpose**: Unit testing and integration testing
- **Usage in Project**:
  - Testing graph algorithms (Dijkstra, A*, BFS, DFS)
  - Testing Union-Find operations
  - API endpoint testing
  - Edge case validation

**Installation**:
```bash
pip install pytest==7.4.0
```

**Test Files**:
- `backend/test_bfs_dfs.py` - BFS/DFS algorithm tests
- `backend/test_union_find.py` - Union-Find tests
- `backend/tests/test_dijkstra.py` - Dijkstra tests

---

#### **Pytest-Cov 4.1.0**
- **Type**: Code coverage plugin for pytest
- **Purpose**: Measure test coverage percentage
- **Usage**: Ensure comprehensive testing of algorithms

**Installation**:
```bash
pip install pytest-cov==4.1.0
```

**Usage**:
```bash
pytest --cov=backend tests/
```

---

#### **Pylint 2.17.0**
- **Type**: Python code linter
- **Purpose**: Code quality analysis and style checking
- **Usage**: Enforce Python coding standards (PEP 8)

**Installation**:
```bash
pip install pylint==2.17.0
```

---

#### **Black (Latest)**
- **Type**: Python code formatter
- **Purpose**: Automatic code formatting
- **Usage**: Consistent code style across project

**Installation**:
```bash
pip install black
```

**Usage**:
```bash
black backend/
```

---

#### **Python-dotenv 1.0.0**
- **Type**: Environment variable manager
- **Purpose**: Load configuration from .env files
- **Usage**: Manage API keys, database credentials, config settings

**Installation**:
```bash
pip install python-dotenv==1.0.0
```

**Usage**:
```python
from dotenv import load_dotenv
import os

load_dotenv()
SECRET_KEY = os.getenv('SECRET_KEY')
```

---

## 3. FRONTEND TECHNOLOGIES

### 3.1 Core Web Technologies

#### **HTML5**
- **Type**: Markup language
- **Purpose**: Structure and content of web pages
- **Features Used**:
  - Semantic HTML (`<nav>`, `<section>`, `<article>`)
  - Forms for user input
  - Canvas for graph visualization
  - SVG for interactive map
  - Data attributes for dynamic content

**Files**:
- `frontend/index.html` - Main route planner interface (462 lines)
- `frontend/admin.html` - Admin dashboard (978 lines)

**Key Elements Used**:
```html
<!-- Form controls -->
<select>, <input>, <button>, <form>

<!-- Layout containers -->
<div>, <section>, <nav>, <footer>

<!-- SVG graphics -->
<svg>, <circle>, <line>, <path>

<!-- Canvas for drawing -->
<canvas id="campus-map"></canvas>
```

---

#### **CSS3**
- **Type**: Styling language
- **Purpose**: Visual design and layout
- **Features Used**:
  - CSS Grid and Flexbox for layout
  - CSS Variables (`:root` custom properties)
  - Animations and transitions
  - Media queries for responsiveness
  - Gradients and shadows
  - Transform and filters

**Files**:
- `frontend/css/style.css` - Main stylesheet (1,110 lines)

**Advanced CSS Features**:
```css
/* CSS Variables */
:root {
    --primary-color: #1e88e5;
    --shadow-lg: 0 10px 25px rgba(0, 0, 0, 0.1);
}

/* Gradients */
background: linear-gradient(135deg, #1e88e5 0%, #1565c0 100%);

/* Animations */
@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    100% { background-position: 100% 50%; }
}

/* Flexbox Layout */
display: flex;
justify-content: space-between;
align-items: center;

/* Responsive Design */
@media (max-width: 768px) {
    .sidebar { width: 100%; }
}
```

---

#### **JavaScript (ES6+)**
- **Type**: Programming language for frontend
- **Purpose**: Interactive functionality and dynamic content
- **ES6+ Features Used**:
  - Arrow functions (`() => {}`)
  - Async/Await for API calls
  - Template literals
  - Destructuring
  - Spread operator
  - Classes and modules
  - Fetch API for HTTP requests

**Files**:
- `frontend/js/main.js` - Main application logic (179 lines)
- `frontend/js/api.js` - API communication module (85 lines)
- `frontend/js/script.js` - Additional utilities

**Key Functionality**:
```javascript
// Async/Await API calls
async function getShortestPath(sourceId, destId) {
    try {
        const response = await fetch(`${API_BASE}/shortest-path`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({source: sourceId, destination: destId})
        });
        return await response.json();
    } catch (error) {
        console.error('Error:', error);
    }
}

// DOM Manipulation
document.getElementById('find-route').addEventListener('click', async () => {
    const sourceId = document.getElementById('source-building').value;
    const destId = document.getElementById('dest-building').value;
    const result = await getShortestPath(sourceId, destId);
    displayRoute(result);
});

// Canvas Drawing
const canvas = document.getElementById('campus-map');
const ctx = canvas.getContext('2d');
ctx.strokeStyle = '#1e88e5';
ctx.lineWidth = 2;
ctx.beginPath();
ctx.moveTo(x1, y1);
ctx.lineTo(x2, y2);
ctx.stroke();
```

---

### 3.2 Frontend Frameworks & Libraries

#### **Bootstrap 5.3.0**
- **Type**: CSS framework
- **Purpose**: Responsive UI components and layout system
- **CDN Link**: `https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css`
- **Components Used**:
  - Grid system (`.container`, `.row`, `.col`)
  - Navigation bar (`.navbar`)
  - Cards (`.card`, `.card-body`)
  - Forms (`.form-control`, `.form-select`)
  - Buttons (`.btn`, `.btn-primary`)
  - Alerts (`.alert`)
  - Modals (`.modal`)
  - Tables (`.table`)
  - Utilities (spacing, colors, typography)

**Why Bootstrap?**
- Rapid UI development
- Mobile-first responsive design
- Consistent cross-browser styling
- Pre-built interactive components
- Comprehensive documentation

**Usage Example**:
```html
<div class="container">
    <div class="row">
        <div class="col-lg-4">
            <div class="card shadow-lg">
                <div class="card-header bg-primary text-white">
                    <h5>Route Planner</h5>
                </div>
                <div class="card-body">
                    <select class="form-select">
                        <option>CSE Block</option>
                    </select>
                    <button class="btn btn-primary mt-3">Find Route</button>
                </div>
            </div>
        </div>
    </div>
</div>
```

---

#### **Font Awesome 6.4.0**
- **Type**: Icon library
- **Purpose**: Vector icons for UI elements
- **CDN Link**: `https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css`
- **Icons Used**:
  - `fa-route` - Navigation icon
  - `fa-map-marker` - Location markers
  - `fa-clock` - Time indicators
  - `fa-shield` - Admin/security
  - `fa-chart-line` - Analytics
  - `fa-exclamation-triangle` - Warnings
  - `fa-check-circle` - Success indicators

**Usage Example**:
```html
<i class="fas fa-route"></i> Campus Route Planner
<i class="fas fa-map-marker-alt"></i> CSE Block
<i class="fas fa-clock"></i> 5 minutes
```

**Why Font Awesome?**
- Scalable vector icons (crisp at any size)
- Consistent icon style
- Large icon library (1000+ icons)
- Easy to customize (color, size, animation)

---

#### **Google Fonts - Inter**
- **Type**: Web font
- **Purpose**: Modern, professional typography
- **CDN Link**: `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap`
- **Font Weights Used**:
  - 400 (Regular) - Body text
  - 500 (Medium) - Labels
  - 600 (Semi-bold) - Headings
  - 700 (Bold) - Emphasis
  - 800 (Extra-bold) - Titles

**Usage in CSS**:
```css
body {
    font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
}
```

**Why Inter?**
- Designed for screen readability
- Professional, modern appearance
- Wide range of weights
- Excellent number rendering (important for metrics)

---

### 3.3 Graphics & Visualization

#### **HTML5 Canvas**
- **Type**: Native browser API
- **Purpose**: Dynamic 2D graphics rendering
- **Usage in Project**:
  - Drawing campus map
  - Visualizing pathways
  - Highlighting routes
  - Animating path traversal
  - Interactive markers

**API Methods Used**:
```javascript
const ctx = canvas.getContext('2d');

// Drawing shapes
ctx.fillRect(x, y, width, height);      // Building blocks
ctx.arc(x, y, radius, 0, Math.PI * 2);  // Circular markers

// Drawing paths
ctx.beginPath();
ctx.moveTo(x1, y1);
ctx.lineTo(x2, y2);
ctx.stroke();

// Styling
ctx.fillStyle = '#1e88e5';
ctx.strokeStyle = '#ef5350';
ctx.lineWidth = 3;
```

---

#### **SVG (Scalable Vector Graphics)**
- **Type**: XML-based vector image format
- **Purpose**: Interactive, scalable map graphics
- **Usage in Project**:
  - Campus map layout
  - Building shapes
  - Pathway connectors
  - Interactive hover effects
  - Zoom-independent rendering

**SVG Elements Used**:
```html
<svg width="800" height="600">
    <!-- Building -->
    <rect x="100" y="100" width="80" height="80" fill="#1e88e5" />
    
    <!-- Pathway -->
    <line x1="100" y1="100" x2="300" y2="200" 
          stroke="#42a5f5" stroke-width="2" />
    
    <!-- Marker -->
    <circle cx="100" cy="100" r="5" fill="#ef5350" />
</svg>
```

---

## 4. DEVELOPMENT ENVIRONMENT

### 4.1 Virtual Environment

#### **Python venv**
- **Type**: Virtual environment tool (built-in)
- **Purpose**: Isolated Python package management
- **Location**: `.venv/` directory
- **Benefits**:
  - Isolated dependencies (no conflicts with system Python)
  - Project-specific package versions
  - Reproducible environment

**Creation & Activation**:
```powershell
# Create virtual environment
python -m venv .venv

# Activate (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Deactivate
deactivate
```

**Virtual Environment Contents**:
```
.venv/
├── Scripts/
│   ├── python.exe        # Python interpreter
│   ├── pip.exe           # Package installer
│   ├── Activate.ps1      # Activation script
│   └── flask.exe         # Flask CLI
├── Lib/
│   └── site-packages/    # Installed packages
└── pyvenv.cfg            # Configuration
```

---

### 4.2 Development Servers

#### **Flask Development Server**
- **Type**: Built-in WSGI server
- **Purpose**: Backend API server
- **Configuration**:
  - Host: `0.0.0.0` (all interfaces)
  - Port: `5000`
  - Debug mode: Enabled
  - Auto-reload: Enabled
- **Features**:
  - Automatic code reload on changes
  - Interactive debugger
  - Request logging

**Start Command**:
```powershell
cd SmartCampusRoutePlanner/backend
python api.py
```

**Server Output**:
```
 * Serving Flask app 'api'
 * Debug mode: on
 * Running on http://0.0.0.0:5000
 * Press Ctrl+C to quit
 * Restarting with stat
```

---

#### **Python HTTP Server**
- **Type**: Built-in HTTP server (`http.server`)
- **Purpose**: Serve frontend static files (HTML/CSS/JS)
- **Configuration**:
  - Port: `8000`
  - Directory: `frontend/`
  - CORS headers enabled
- **Implementation**: `frontend_server.py`

**Start Command**:
```powershell
cd SmartCampusRoutePlanner
python frontend_server.py
```

**Code**:
```python
import http.server
import socketserver

PORT = 8000
Handler = http.server.SimpleHTTPRequestHandler

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"Frontend server at http://localhost:{PORT}")
    httpd.serve_forever()
```

---

### 4.3 IDE / Code Editor

#### **Visual Studio Code**
- **Type**: Source code editor
- **Extensions Used**:
  - Python (Microsoft) - Python support
  - Pylance - Python language server
  - Black Formatter - Code formatting
  - HTML CSS Support - Web development
  - JavaScript (ES6) code snippets
  - Live Server - Frontend testing

**Workspace Structure**:
```
DSA PART B/
├── SmartCampusRoutePlanner/
│   ├── backend/
│   ├── frontend/
│   └── documentation/
├── Files/
└── .venv/
```

---

## 5. PYTHON DEPENDENCIES

### Complete requirements.txt Breakdown

```ini
# ============================================================
# WEB FRAMEWORK
# ============================================================
flask                   # Web framework for REST API
flask-cors==3.0.10      # Cross-origin resource sharing support

# ============================================================
# DATA SCIENCE & NUMERICAL
# ============================================================
numpy                   # Numerical array operations
pandas                  # Data analysis and manipulation
matplotlib              # Data visualization and plotting

# ============================================================
# TESTING
# ============================================================
pytest==7.4.0           # Unit testing framework
pytest-cov==4.1.0       # Test coverage measurement

# ============================================================
# UTILITIES
# ============================================================
python-dotenv==1.0.0    # Environment variable management

# ============================================================
# CODE QUALITY
# ============================================================
pylint==2.17.0          # Code analysis and linting
black                   # Code formatter (PEP 8)

# ============================================================
# BUILT-IN MODULES (No installation needed)
# ============================================================
# json          - JSON parsing
# sys           - System operations
# os            - Operating system interface
# pathlib       - File path operations
# datetime      - Date/time manipulation
# typing        - Type hints
# collections   - defaultdict, deque
# http.server   - HTTP server
# socketserver  - Socket server
```

---

### Dependency Size & Installation

| Package | Version | Size | Purpose |
|---------|---------|------|---------|
| Flask | 3.1.2 | ~500 KB | Web framework |
| flask-cors | 3.0.10 | ~20 KB | CORS support |
| NumPy | Latest | ~15 MB | Numerical computing |
| Pandas | Latest | ~30 MB | Data analysis |
| Matplotlib | Latest | ~25 MB | Plotting |
| Pytest | 7.4.0 | ~3 MB | Testing |
| Pytest-cov | 4.1.0 | ~150 KB | Coverage |
| Python-dotenv | 1.0.0 | ~30 KB | Config |
| Pylint | 2.17.0 | ~2 MB | Linting |
| Black | Latest | ~1 MB | Formatting |

**Total Size**: ~77 MB

---

## 6. APIS AND PROTOCOLS

### 6.1 REST API Architecture

#### **API Design Pattern**
- **Type**: RESTful Web API
- **Format**: JSON Request/Response
- **Protocol**: HTTP/1.1
- **Base URL**: `http://localhost:5000/api`

#### **HTTP Methods Used**
```
GET  - Retrieve data (buildings, graph info)
POST - Create/Compute (routes, analysis)
```

---

### 6.2 API Endpoints

#### **Building Management**
```http
GET /api/buildings
Response: [{id: 1, name: "CSE Block", x: 100, y: 0, type: "classroom"}, ...]
```

#### **Route Planning**
```http
POST /api/shortest-path
Request: {
    "source": 3,
    "destination": 7,
    "algorithm": "dijkstra"
}
Response: {
    "path": [3, 6, 7],
    "distance": 530,
    "time": 0.005,
    "algorithm": "dijkstra"
}
```

#### **Network Analysis**
```http
POST /api/analysis/bfs
Response: {
    "visited_order": [1, 2, 3, ...],
    "layers": [[1], [2, 3], [4, 5, 6], ...]
}

POST /api/analysis/dfs
Response: {
    "visited_order": [1, 2, 4, ...],
    "recursion_depth": 5
}

POST /api/analysis/union-find
Response: {
    "final_components": 1,
    "component_details": [{id: 1, buildings: [...], size: 10}]
}

POST /api/analysis/network-resilience
Response: {
    "resilience_score": 64.795,
    "blocked_pathways": 1,
    "connectivity_status": "connected"
}
```

#### **Admin Operations**
```http
POST /api/admin/block-pathway
Request: {
    "building1_id": 3,
    "building2_id": 4,
    "reason": "Maintenance",
    "duration_hours": 24
}
Response: {"success": true, "message": "Pathway blocked"}

POST /api/admin/unblock-pathway
Request: {"building1_id": 3, "building2_id": 4}
Response: {"success": true, "message": "Pathway unblocked"}

GET /api/admin/blocked-pathways
Response: [{pathway_id: "3-4", reason: "Maintenance", ...}, ...]
```

---

### 6.3 Fetch API (Frontend)

#### **JavaScript Fetch API**
- **Type**: Native browser API for HTTP requests
- **Purpose**: Communicate with backend API
- **Features Used**:
  - Async/Await syntax
  - JSON parsing
  - Error handling
  - POST with JSON body

**Implementation Example**:
```javascript
async function apiGetShortestPath(sourceId, destId, algorithm) {
    const response = await fetch('http://localhost:5000/api/shortest-path', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            source: sourceId,
            destination: destId,
            algorithm: algorithm
        })
    });
    
    if (!response.ok) throw new Error('API request failed');
    return await response.json();
}
```

---

## 7. DATA STORAGE

### 7.1 File System Storage

#### **JSON Files**
- **Location**: `backend/data/blocked_pathways.json`
- **Purpose**: Persistent storage of blocked pathways
- **Format**:
```json
{
    "3-4": {
        "pathway_id": "3-4",
        "building1_id": 3,
        "building2_id": 4,
        "reason": "Maintenance",
        "blocked_by": "admin",
        "blocked_at": "2026-02-09T01:38:14.858870",
        "expected_unblock": "2026-02-09T20:08:14.502Z",
        "unblock_time": null,
        "notes": ""
    }
}
```

**Operations**:
- **Read**: Load blocked pathways on server startup
- **Write**: Save when pathway is blocked/unblocked
- **Update**: Modify existing blockage records

---

### 7.2 In-Memory Data Structures

#### **Graph Storage (Adjacency List)**
```python
# Buildings dictionary
campus.buildings: Dict[int, Building] = {
    1: Building(1, "Main Gate", 0, 0, "junction"),
    2: Building(2, "Admin Office", 100, 50, "administrative"),
    # ... 10 buildings total
}

# Adjacency list
campus.adjacency_list: Dict[int, List[Edge]] = {
    1: [Edge(destination=Building(2), distance=80), ...],
    2: [Edge(destination=Building(1), distance=80), ...],
    # ... connections for all buildings
}
```

**Memory Usage**: ~2.8 KB for entire campus graph

---

## 8. DEVELOPMENT TOOLS

### 8.1 Version Control

#### **Git**
- **Type**: Distributed version control system
- **Purpose**: Track code changes, collaboration
- **Usage**: Manage project history and branches

---

### 8.2 Package Management

#### **pip 24.x**
- **Type**: Python package installer
- **Purpose**: Install and manage Python dependencies
- **Commands Used**:
```bash
pip install -r requirements.txt   # Install all dependencies
pip list                           # List installed packages
pip freeze > requirements.txt      # Export dependencies
```

---

### 8.3 Terminal

#### **Windows PowerShell**
- **Type**: Command-line shell
- **Purpose**: Run scripts, manage servers, execute commands
- **Commands Used**:
```powershell
# Virtual environment
.venv\Scripts\Activate.ps1

# Start servers
python backend/api.py
python frontend_server.py

# Run tests
pytest backend/tests/

# Check ports
netstat -ano | findstr :5000
```

---

## 9. LIBRARIES AND FRAMEWORKS SUMMARY

### Complete Technology Matrix

| Category | Technology | Version | Purpose | Installation |
|----------|-----------|---------|---------|--------------|
| **Backend Framework** | Flask | 3.1.2 | Web API server | `pip install flask` |
| **CORS Support** | Flask-CORS | 3.0.10 | Cross-origin requests | `pip install flask-cors` |
| **Runtime** | Python | 3.14.2 | Backend execution | System install |
| **Frontend UI** | Bootstrap | 5.3.0 | Responsive design | CDN |
| **Icons** | Font Awesome | 6.4.0 | UI icons | CDN |
| **Typography** | Google Fonts (Inter) | - | Web fonts | CDN |
| **Data Analysis** | Pandas | Latest | Data manipulation | `pip install pandas` |
| **Numerical** | NumPy | Latest | Array operations | `pip install numpy` |
| **Visualization** | Matplotlib | Latest | Charts/graphs | `pip install matplotlib` |
| **Testing** | Pytest | 7.4.0 | Unit tests | `pip install pytest` |
| **Coverage** | Pytest-cov | 4.1.0 | Test coverage | `pip install pytest-cov` |
| **Linting** | Pylint | 2.17.0 | Code quality | `pip install pylint` |
| **Formatting** | Black | Latest | Code formatting | `pip install black` |
| **Config** | Python-dotenv | 1.0.0 | Environment vars | `pip install python-dotenv` |
| **Graphics** | HTML5 Canvas | Native | 2D drawing | Browser API |
| **Graphics** | SVG | Native | Vector graphics | Browser API |
| **HTTP Client** | Fetch API | Native | API requests | Browser API |
| **Virtual Env** | venv | Built-in | Isolated packages | Python module |
| **Frontend Server** | http.server | Built-in | Static file server | Python module |

---

## 10. INSTALLATION COMMANDS

### Complete Setup Instructions

#### **Step 1: Create Virtual Environment**
```powershell
# Navigate to project directory
cd "E:\RVCE\IS II YEAR\RV - 3rd SEM\PROJECTS\DSA PART B"

# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows PowerShell)
.venv\Scripts\Activate.ps1
```

#### **Step 2: Install Python Dependencies**
```powershell
# Install all requirements
pip install -r SmartCampusRoutePlanner/requirements.txt

# Or install individually:
pip install flask flask-cors
pip install numpy pandas matplotlib
pip install pytest pytest-cov
pip install pylint black python-dotenv
```

#### **Step 3: Verify Installation**
```powershell
# Check Python version
python --version
# Output: Python 3.14.2

# Check installed packages
pip list

# Expected output includes:
# flask                3.1.2
# flask-cors           3.0.10
# numpy                (latest)
# pandas               (latest)
# matplotlib           (latest)
# pytest               7.4.0
# pytest-cov           4.1.0
# pylint               2.17.0
# black                (latest)
# python-dotenv        1.0.0
```

#### **Step 4: Start Backend Server**
```powershell
# Navigate to backend directory
cd SmartCampusRoutePlanner/backend

# Start Flask API server
python api.py

# Server starts on: http://localhost:5000
```

#### **Step 5: Start Frontend Server**
```powershell
# Open new terminal, activate venv
.venv\Scripts\Activate.ps1

# Navigate to SmartCampusRoutePlanner
cd SmartCampusRoutePlanner

# Start frontend server
python frontend_server.py

# Server starts on: http://localhost:8000
```

#### **Step 6: Access Application**
```
Open browser and navigate to:
- Frontend: http://localhost:8000
- Admin Panel: http://localhost:8000/admin.html
- API Documentation: http://localhost:5000/api/buildings
```

---

### Quick Reference - Technology Versions

```yaml
Backend:
  Python: 3.14.2
  Flask: 3.1.2
  Flask-CORS: 3.0.10

Frontend:
  HTML: HTML5
  CSS: CSS3
  JavaScript: ES6+
  Bootstrap: 5.3.0
  Font Awesome: 6.4.0
  Google Fonts: Inter

Data Science:
  NumPy: Latest compatible
  Pandas: Latest compatible
  Matplotlib: Latest compatible

Testing:
  Pytest: 7.4.0
  Pytest-cov: 4.1.0

Code Quality:
  Pylint: 2.17.0
  Black: Latest compatible

Utilities:
  Python-dotenv: 1.0.0

Servers:
  Backend: Flask dev server (port 5000)
  Frontend: http.server (port 8000)

Environment:
  Virtual Environment: Python venv
  OS: Windows
  Shell: PowerShell
```

---

## 📝 PRESENTATION TALKING POINTS

### For Faculty Demonstration

**1. Backend Stack**:
- "We used **Flask 3.1.2**, a lightweight Python web framework, to build our REST API"
- "**Flask-CORS** enables frontend-backend communication across different ports"
- "All algorithms implemented in **Python 3.14.2** with object-oriented design"

**2. Frontend Stack**:
- "Frontend built with **HTML5, CSS3, and vanilla JavaScript** for maximum performance"
- "Used **Bootstrap 5** for responsive design - works on desktop, tablet, and mobile"
- "**Font Awesome 6.4.0** provides professional icons throughout the interface"

**3. Data Science Tools**:
- "**NumPy** handles complex distance calculations for A* heuristic"
- "**Matplotlib** generates performance comparison graphs"
- "**Pandas** used for analyzing algorithm performance metrics"

**4. Development Practices**:
- "**Pytest** ensures all algorithms work correctly with automated tests"
- "**Virtual environment** isolates project dependencies"
- "Code formatted with **Black** and analyzed with **Pylint** for quality"

**5. Architecture**:
- "Client-server architecture with RESTful API design"
- "JSON for data exchange between frontend and backend"
- "Persistent storage using JSON files for blocked pathway data"

---

## ✅ COMPLETE TECHNOLOGY CHECKLIST

### Backend
- [x] Flask 3.1.2 - Web framework
- [x] Flask-CORS 3.0.10 - CORS support
- [x] Python 3.14.2 - Runtime
- [x] NumPy - Numerical operations
- [x] Pandas - Data analysis
- [x] Matplotlib - Visualization
- [x] JSON - Data serialization (built-in)

### Frontend
- [x] HTML5 - Structure
- [x] CSS3 - Styling (1,110 lines)
- [x] JavaScript ES6+ - Functionality
- [x] Bootstrap 5.3.0 - UI framework
- [x] Font Awesome 6.4.0 - Icons
- [x] Google Fonts (Inter) - Typography
- [x] Canvas API - Graphics
- [x] SVG - Vector graphics
- [x] Fetch API - HTTP requests

### Development Tools
- [x] Python venv - Virtual environment
- [x] Pytest 7.4.0 - Testing
- [x] Pytest-cov 4.1.0 - Coverage
- [x] Pylint 2.17.0 - Linting
- [x] Black - Code formatting
- [x] Python-dotenv 1.0.0 - Config
- [x] VS Code - IDE
- [x] Git - Version control

### Servers
- [x] Flask dev server (port 5000)
- [x] Python http.server (port 8000)

### APIs
- [x] Custom REST API (10+ endpoints)
- [x] JSON Request/Response format
- [x] CORS-enabled communication

### Data Storage
- [x] JSON files (blocked_pathways.json)
- [x] In-memory adjacency list
- [x] Python dictionaries

---

## 🎯 SUMMARY

**Total Technologies**: 25+

**Backend**: 10 (Python, Flask, extensions, libraries)  
**Frontend**: 8 (HTML/CSS/JS, Bootstrap, Font Awesome, fonts, Canvas, SVG)  
**Development**: 7 (venv, pytest, pylint, black, dotenv, VS Code, Git)

**Lines of Code**:
- Backend: ~3,000 lines (Python)
- Frontend: ~2,600 lines (HTML/CSS/JS)
- **Total**: ~5,600 lines

**Ready for faculty demonstration!** 🎓
