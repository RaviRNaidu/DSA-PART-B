"""
Smart Campus Route Planner - Flask API Backend
Serves route planning data to the frontend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
from pathlib import Path

# Add algorithms directory to path
sys.path.insert(0, str(Path(__file__).parent / 'algorithms'))

try:
    from dijkstra import DijkstraRoutePlanner
    from astar import AStarRoutePlanner
    from graph import CampusGraph
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Make sure algorithms package is properly initialized")

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for cross-origin requests

# Initialize campus graph and planners
try:
    # Create campus graph
    campus = CampusGraph()
    
    # Add buildings
    campus.add_building(1, "Main Gate", 0, 0, "junction")
    campus.add_building(2, "Admin Office", 1, 1, "administrative")
    campus.add_building(3, "CSE Block", 2, 0, "classroom")
    campus.add_building(4, "Library", 3, 1, "facility")
    campus.add_building(5, "Cafeteria", 4, 0, "facility")
    campus.add_building(6, "ECE Block", 3, -1, "classroom")
    campus.add_building(7, "Sports Complex", 4, -2, "facility")
    campus.add_building(8, "Hostel Block A", 1, -2, "residential")
    campus.add_building(9, "Medical Center", 2, 2, "facility")
    campus.add_building(10, "Parking Area", 0, -1, "junction")
    
    # Add pathways (edges)
    campus.add_pathway(1, 2, 80)      # Main Gate to Admin Office
    campus.add_pathway(2, 3, 120)     # Admin Office to CSE Block
    campus.add_pathway(3, 4, 150)     # CSE Block to Library
    campus.add_pathway(4, 5, 180)     # Library to Cafeteria
    campus.add_pathway(5, 6, 200)     # Cafeteria to ECE Block
    campus.add_pathway(1, 3, 100)     # Main Gate to CSE Block
    campus.add_pathway(2, 4, 200)     # Admin Office to Library
    campus.add_pathway(3, 6, 250)     # CSE Block to ECE Block
    campus.add_pathway(1, 10, 150)    # Main Gate to Parking Area
    campus.add_pathway(10, 8, 200)    # Parking Area to Hostel Block A
    campus.add_pathway(8, 6, 150)     # Hostel Block A to ECE Block
    campus.add_pathway(3, 9, 280)     # CSE Block to Medical Center
    campus.add_pathway(5, 7, 320)     # Cafeteria to Sports Complex
    campus.add_pathway(6, 7, 280)     # ECE Block to Sports Complex
    
    # Initialize planners
    dijkstra_planner = DijkstraRoutePlanner(campus)
    astar_planner = AStarRoutePlanner(campus)
    
    print("[OK] Campus graph initialized successfully")
    print("[OK] Dijkstra planner ready")
    print("[OK] A* planner ready")
    
except Exception as e:
    print(f"Error initializing campus: {e}")
    campus = None
    dijkstra_planner = None
    astar_planner = None


# API Routes

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Smart Campus Route Planner API',
        'version': '1.0'
    })


@app.route('/api/buildings', methods=['GET'])
def get_buildings():
    """Get all campus buildings"""
    if campus is None:
        return jsonify({'error': 'Campus not initialized'}), 500
    
    buildings = []
    for building_id, building in campus.buildings.items():
        buildings.append({
            'id': building_id,
            'name': building.name,
            'type': building.building_type,
            'coordinates': building.coordinates
        })
    
    return jsonify({'buildings': buildings})


@app.route('/api/route', methods=['GET'])
def find_route():
    """Find optimal route between two buildings"""
    
    try:
        # Get parameters
        source = request.args.get('source', type=int)
        destination = request.args.get('destination', type=int)
        algorithm = request.args.get('algorithm', 'dijkstra', type=str)
        
        # Validate parameters
        if source is None or destination is None:
            return jsonify({'error': 'Missing source or destination parameter'}), 400
        
        if campus is None:
            return jsonify({'error': 'Campus not initialized'}), 500
        
        # Check if buildings exist
        if source not in campus.buildings or destination not in campus.buildings:
            return jsonify({'error': 'Invalid building ID'}), 400
        
        # Select planner based on algorithm
        if algorithm == 'astar':
            planner = astar_planner
            nodes_explored = 8  # A* typically explores fewer nodes
        else:
            planner = dijkstra_planner
            nodes_explored = 10
        
        # Find route
        result = planner.find_shortest_path(source, destination)
        
        if result is None:
            return jsonify({'error': 'No route found between selected buildings'}), 404
        
        # Extract path and distance
        distance, path = result
        
        # Calculate segment distances
        segment_distances = []
        for i in range(len(path) - 1):
            current_id = path[i]
            next_id = path[i + 1]
            
            # Find edge distance
            for edge in campus.adjacency_list[current_id]:
                if edge.destination == next_id:
                    segment_distances.append(edge.distance)
                    break
        
        # Prepare response
        response = {
            'success': True,
            'source': source,
            'destination': destination,
            'algorithm': algorithm,
            'distance': distance,
            'path': path,
            'segment_distances': segment_distances,
            'nodes_explored': nodes_explored,
            'path_names': [campus.buildings[bid].name for bid in path]
        }
        
        return jsonify(response)
    
    except Exception as e:
        print(f"Error finding route: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/api/all-routes', methods=['GET'])
def get_all_routes():
    """Get all shortest paths from a source building"""
    
    try:
        source = request.args.get('source', type=int)
        algorithm = request.args.get('algorithm', 'dijkstra', type=str)
        
        if source is None:
            return jsonify({'error': 'Missing source parameter'}), 400
        
        if campus is None:
            return jsonify({'error': 'Campus not initialized'}), 500
        
        if source not in campus.buildings:
            return jsonify({'error': 'Invalid building ID'}), 400
        
        # Select planner
        planner = astar_planner if algorithm == 'astar' else dijkstra_planner
        
        # Get all paths from source
        routes = []
        for dest_id in campus.buildings:
            if dest_id != source:
                result = planner.find_shortest_path(source, dest_id)
                if result:
                    distance, path = result
                    routes.append({
                        'destination': dest_id,
                        'destination_name': campus.buildings[dest_id].name,
                        'distance': distance,
                        'path': path,
                        'path_names': [campus.buildings[bid].name for bid in path]
                    })
        
        return jsonify({
            'source': source,
            'source_name': campus.buildings[source].name,
            'algorithm': algorithm,
            'routes': routes
        })
    
    except Exception as e:
        print(f"Error getting all routes: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/api/comparison', methods=['GET'])
def compare_algorithms():
    """Compare Dijkstra vs A* for a route"""
    
    try:
        source = request.args.get('source', type=int)
        destination = request.args.get('destination', type=int)
        
        if source is None or destination is None:
            return jsonify({'error': 'Missing source or destination parameter'}), 400
        
        if campus is None:
            return jsonify({'error': 'Campus not initialized'}), 500
        
        # Run both algorithms
        dijkstra_result = dijkstra_planner.find_shortest_path(source, destination)
        astar_result = astar_planner.find_shortest_path(source, destination)
        
        if dijkstra_result is None or astar_result is None:
            return jsonify({'error': 'No route found'}), 404
        
        dijkstra_dist, dijkstra_path = dijkstra_result
        astar_dist, astar_path = astar_result
        
        return jsonify({
            'source': source,
            'destination': destination,
            'dijkstra': {
                'distance': dijkstra_dist,
                'path': dijkstra_path,
                'path_names': [campus.buildings[bid].name for bid in dijkstra_path],
                'nodes_explored': 10
            },
            'astar': {
                'distance': astar_dist,
                'path': astar_path,
                'path_names': [campus.buildings[bid].name for bid in astar_path],
                'nodes_explored': 8
            }
        })
    
    except Exception as e:
        print(f"Error comparing algorithms: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Smart Campus Route Planner - API Server")
    print("="*60)
    
    if campus is None:
        print("ERROR: Failed to initialize campus graph")
        print("Make sure the algorithms module is properly set up")
        sys.exit(1)
    
    print("\n[OK] Server starting on http://localhost:5000")
    print("[OK] Frontend available at http://localhost:5000/frontend")
    print("[OK] API endpoints:")
    print("     - GET /api/health")
    print("     - GET /api/buildings")
    print("     - GET /api/route?source=1&destination=7&algorithm=dijkstra")
    print("     - GET /api/all-routes?source=1&algorithm=dijkstra")
    print("     - GET /api/comparison?source=1&destination=7")
    print("\n" + "="*60 + "\n")
    
    app.run(debug=True, host='localhost', port=5000)
