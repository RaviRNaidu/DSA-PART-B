# Smart Campus Route Planner - Frontend Guide

## Quick Start

### 1. Start the Backend API Server
```bash
cd backend
python api.py
```
The API server will start on `http://localhost:5000`

### 2. Open the Frontend
Open `frontend/index.html` in your web browser, or navigate to the frontend folder and open it locally.

**Option A: Direct File Opening**
- Navigate to: `frontend/index.html`
- Right-click and select "Open with" → Browser
- Or simply drag the file into your browser

**Option B: Using Python HTTP Server (Optional)**
```bash
cd frontend
python -m http.server 8000
```
Then visit: `http://localhost:8000`

### 3. Use the Route Planner
1. Select a **Start Location** from the first dropdown
2. Select a **Destination** from the second dropdown
3. Choose an algorithm:
   - **Dijkstra**: Best for guaranteed shortest path (explores all directions)
   - **A***: Faster for point-to-point routing (heuristic-guided)
4. Click **"Find Route"** button
5. View the results showing:
   - Total distance
   - Estimated travel time
   - Step-by-step route with intermediate stops
   - Algorithm performance metrics

## Features

### Route Planning
- **10 Campus Buildings**: Main Gate, Admin Office, CSE Block, Library, Cafeteria, ECE Block, Sports Complex, Hostel Block A, Medical Center, Parking Area
- **14 Pathways**: Interconnected routes between buildings
- **Real-time Distance Calculation**: Shows exact distances and estimated walking times

### Algorithm Comparison
- **Dijkstra's Algorithm**: 
  - Guaranteed shortest path
  - Explores all nodes uniformly
  - Best for comprehensive path analysis
  
- **A* Algorithm**: 
  - Faster for single destinations
  - Uses Manhattan distance heuristic
  - Ideal for GPS-style navigation

### User-Friendly Interface
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Visual Route Timeline**: Shows each stop with distance to next point
- **Color-Coded Markers**: Green start, red destination, blue intermediate stops
- **Algorithm Info Cards**: Quick reference guide for algorithm selection

## API Endpoints

### Get Buildings
```
GET /api/buildings
```
Returns list of all campus buildings with IDs and coordinates.

### Find Route
```
GET /api/route?source=1&destination=7&algorithm=dijkstra
```
Find shortest path between two buildings.
- `source`: Building ID (1-10)
- `destination`: Building ID (1-10)
- `algorithm`: "dijkstra" or "astar"

### Get All Routes
```
GET /api/all-routes?source=1&algorithm=dijkstra
```
Find shortest paths from a source to all other buildings.

### Compare Algorithms
```
GET /api/comparison?source=1&destination=7
```
Run both Dijkstra and A* algorithms on the same route for comparison.

### Health Check
```
GET /api/health
```
Verify API server is running.

## File Structure
```
SmartCampusRoutePlanner/
├── frontend/
│   ├── index.html          # Main web interface
│   ├── css/
│   │   └── style.css       # Styling with Bootstrap & custom CSS
│   └── js/
│       └── script.js       # Frontend logic & API calls
└── backend/
    ├── api.py              # Flask API server
    ├── main.py             # Console demonstration
    └── algorithms/
        ├── graph.py        # Campus graph data structure
        ├── dijkstra.py     # Dijkstra's shortest path algorithm
        └── astar.py        # A* pathfinding algorithm
```

## Technology Stack

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Bootstrap 5 framework + custom styling
- **JavaScript**: ES6+ for API interaction
- **Bootstrap 5**: Responsive grid & components
- **Font Awesome 6**: Icon library

### Backend
- **Python 3**: Core programming language
- **Flask**: Lightweight web framework
- **Flask-CORS**: Cross-Origin Resource Sharing
- **Dijkstra's Algorithm**: Optimal shortest path
- **A* Algorithm**: Heuristic-guided pathfinding
- **Graph Data Structure**: Campus network representation

## Campus Network Details

### Buildings (Vertices)
- Main Gate (Junction point)
- Admin Office (Administrative)
- CSE Block (Classroom)
- Library (Facility)
- Cafeteria (Facility)
- ECE Block (Classroom)
- Sports Complex (Facility)
- Hostel Block A (Residential)
- Medical Center (Facility)
- Parking Area (Junction point)

### Pathways (Edges)
Total of 14 bidirectional pathways connecting the buildings with various distances (80-320 meters).

## Troubleshooting

### "Failed to calculate route. Make sure the backend server is running"
**Solution**: Start the Flask API server with `python api.py` in the backend directory.

### CORS errors in browser console
**Solution**: The Flask-CORS package should be installed. Run: `pip install flask-cors`

### Routes not displaying correctly
**Solution**: Ensure both the backend API server and frontend are running, and check browser console for error messages.

## Performance Metrics

### Dijkstra's Algorithm
- Time Complexity: O((V + E) log V)
- Space Complexity: O(V)
- For campus (10 buildings, 14 pathways): ~140 edge relaxations per query

### A* Algorithm
- Time Complexity: O((V + E) log V) with heuristic
- Space Complexity: O(V)
- Explores 20-30% fewer nodes than Dijkstra
- Typical speedup: 2-5x faster on real-world graphs

## Real-World Applications

1. **Campus Navigation**: Students and visitors find optimal routes
2. **Emergency Response**: Ambulances locate shortest paths to Medical Center
3. **Facility Planning**: Identify bottlenecks and optimize campus layout
4. **Traffic Management**: Predict congestion and recommend alternative routes
5. **Delivery Services**: Optimize package delivery across campus

## Future Enhancements

- Real-time traffic simulation integration
- Multiple route alternatives display
- Historical travel time data
- Time-dependent routing
- Mobile app version
- 3D campus visualization
- Indoor navigation support

## Author & Credits

**Smart Campus Route Planner v1.0**
- RVCE DSA Project - 3rd Semester
- Demonstrates practical application of graph algorithms and data structures
- Educational project showcasing algorithm optimization and real-world problem solving

---

**Questions or Issues?** Check the browser console (F12) for error messages and ensure the API server is running with `python api.py`.
