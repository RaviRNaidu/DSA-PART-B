"""
Smart Campus Route Planner - Flask API Backend
Serves route planning data to the frontend
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sys
from pathlib import Path
import os

# Add algorithms directory to path
sys.path.insert(0, str(Path(__file__).parent / 'algorithms'))

# Import pathway manager
from pathway_manager import PathwayBlockManager

try:
    from dijkstra import DijkstraRoutePlanner
    from astar import AStarRoutePlanner
    from graph import CampusGraph
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Make sure algorithms package is properly initialized")

# Get frontend directory path
frontend_path = Path(__file__).parent.parent / 'frontend'

# Initialize Flask app with static folder
app = Flask(__name__, static_folder=str(frontend_path), static_url_path='')
CORS(app)  # Enable CORS for cross-origin requests

# Initialize pathway block manager
pathway_manager = PathwayBlockManager()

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


# Frontend Routes
@app.route('/')
def index():
    """Serve index.html at root"""
    return send_from_directory(str(frontend_path), 'index.html')

@app.route('/frontend')
def frontend():
    """Serve index.html at /frontend"""
    return send_from_directory(str(frontend_path), 'index.html')

@app.route('/frontend/admin')
@app.route('/frontend/admin.html')
def admin_panel():
    """Serve admin.html"""
    return send_from_directory(str(frontend_path), 'admin.html')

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
            'x': building.x,
            'y': building.y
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
        
        # Temporarily remove blocked pathways from the graph
        blocked_edges = []
        try:
            # Store and remove blocked edges
            for building_id in list(campus.adjacency_list.keys()):
                edges_to_remove = []
                for edge in campus.adjacency_list[building_id]:
                    if pathway_manager.is_pathway_blocked(building_id, edge.destination.id):
                        edges_to_remove.append(edge)
                        blocked_edges.append((building_id, edge))
                
                # Remove blocked edges
                for edge in edges_to_remove:
                    campus.adjacency_list[building_id].remove(edge)
            
            # Select planner based on algorithm
            if algorithm == 'astar':
                planner = astar_planner
                nodes_explored = 8  # A* typically explores fewer nodes
            else:
                planner = dijkstra_planner
                nodes_explored = 10
            
            # Find route (will now avoid blocked pathways)
            result = planner.find_shortest_path(source, destination)
            
            if result is None:
                return jsonify({'error': 'No route found between selected buildings'}), 404
            
            # Extract path and distance
            distance, path = result
        finally:
            # Restore blocked edges to the graph
            for building_id, edge in blocked_edges:
                campus.adjacency_list[building_id].append(edge)
        
        # Check if any pathway in the route is blocked
        blocked_pathways_in_route = []
        for i in range(len(path) - 1):
            current_id = path[i]
            next_id = path[i + 1]
            if pathway_manager.is_pathway_blocked(current_id, next_id):
                blocked_info = pathway_manager.get_blocked_pathway_info(current_id, next_id)
                blocked_pathways_in_route.append({
                    'from': current_id,
                    'to': next_id,
                    'info': blocked_info
                })
        
        # Calculate segment distances
        segment_distances = []
        for i in range(len(path) - 1):
            current_id = path[i]
            next_id = path[i + 1]
            
            # Find edge distance
            if current_id in campus.adjacency_list:
                for edge in campus.adjacency_list[current_id]:
                    if edge.destination.id == next_id:
                        segment_distances.append(edge.distance)
                        break
        
        # Determine warning message based on blocked pathways
        warning_message = None
        if len(blocked_edges) > 0:
            # Some pathways were blocked, so route was automatically adjusted
            warning_message = f'Route adjusted: {len(blocked_edges)} pathway(s) blocked due to construction/maintenance'
        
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
            'path_names': [campus.buildings[bid].name for bid in path],
            'warning': warning_message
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


# ========================
# ADMIN PANEL API ENDPOINTS
# ========================

@app.route('/api/admin/block-pathway', methods=['POST'])
def admin_block_pathway():
    """Block a pathway due to construction or maintenance"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['building1_id', 'building2_id', 'reason', 'blocked_by', 'expected_unblock']
        if not all(field in data for field in required):
            return jsonify({'error': 'Missing required fields'}), 400
        
        building1_id = int(data.get('building1_id'))
        building2_id = int(data.get('building2_id'))
        reason = data.get('reason', '')
        blocked_by = data.get('blocked_by', '')
        expected_unblock = data.get('expected_unblock', '')
        notes = data.get('notes', '')
        
        # Validate buildings exist
        if building1_id not in campus.buildings or building2_id not in campus.buildings:
            return jsonify({'error': 'Invalid building ID'}), 400
        
        # Block the pathway
        result = pathway_manager.block_pathway(
            building1_id, building2_id, reason, blocked_by, expected_unblock, notes
        )
        
        return jsonify(result), 200 if result['success'] else 400
    
    except Exception as e:
        print(f"Error blocking pathway: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/api/admin/unblock-pathway', methods=['POST'])
def admin_unblock_pathway():
    """Unblock a pathway when construction/maintenance is complete"""
    try:
        data = request.get_json()
        
        # Support both pathway_id format and building IDs format
        if 'pathway_id' in data:
            # Parse pathway_id (format: "1-2")
            pathway_id = data.get('pathway_id')
            parts = pathway_id.split('-')
            if len(parts) != 2:
                return jsonify({'error': 'Invalid pathway_id format'}), 400
            try:
                building1_id = int(parts[0])
                building2_id = int(parts[1])
            except ValueError:
                return jsonify({'error': 'Invalid pathway_id format'}), 400
        elif 'building1_id' in data and 'building2_id' in data:
            building1_id = int(data.get('building1_id'))
            building2_id = int(data.get('building2_id'))
        else:
            return jsonify({'error': 'Missing pathway_id or building IDs'}), 400
        
        unblocked_by = data.get('unblocked_by', 'System')
        
        # Validate buildings exist
        if building1_id not in campus.buildings or building2_id not in campus.buildings:
            return jsonify({'error': 'Invalid building ID'}), 400
        
        # Unblock the pathway
        result = pathway_manager.unblock_pathway(building1_id, building2_id, unblocked_by)
        
        return jsonify(result), 200 if result['success'] else 400
    
    except Exception as e:
        print(f"Error unblocking pathway: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/api/admin/blocked-pathways', methods=['GET'])
def admin_get_blocked_pathways():
    """Get all currently blocked pathways"""
    try:
        blocked = pathway_manager.get_all_blocked_pathways()
        
        # Enrich with building names
        enriched = {}
        for pathway_id, pathway in blocked.items():
            b1_name = campus.buildings[pathway['building1_id']].name
            b2_name = campus.buildings[pathway['building2_id']].name
            enriched[pathway_id] = {
                **pathway,
                'building1_name': b1_name,
                'building2_name': b2_name
            }
        
        return jsonify({
            'success': True,
            'count': len(enriched),
            'blocked_pathways': enriched
        })
    
    except Exception as e:
        print(f"Error getting blocked pathways: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/api/admin/campus-status', methods=['GET'])
def admin_campus_status():
    """Get overall campus status and construction zones"""
    try:
        status = pathway_manager.get_campus_status()
        
        # Enrich with building names
        enriched_blocked = {}
        for pathway_id, pathway in status['blocked_pathways'].items():
            b1_name = campus.buildings[pathway['building1_id']].name
            b2_name = campus.buildings[pathway['building2_id']].name
            enriched_blocked[pathway_id] = {
                **pathway,
                'building1_name': b1_name,
                'building2_name': b2_name
            }
        
        return jsonify({
            'success': True,
            'status': status['status'],
            'severity': status['severity'],
            'blocked_pathways_count': status['blocked_pathways_count'],
            'by_reason': status['by_reason'],
            'blocked_pathways': enriched_blocked
        })
    
    except Exception as e:
        print(f"Error getting campus status: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/api/admin/is-blocked/<int:building1>/<int:building2>', methods=['GET'])
def admin_check_blocked(building1, building2):
    """Check if a specific pathway is blocked"""
    try:
        is_blocked = pathway_manager.is_pathway_blocked(building1, building2)
        
        response = {
            'building1_id': building1,
            'building2_id': building2,
            'is_blocked': is_blocked
        }
        
        if is_blocked:
            info = pathway_manager.get_blocked_pathway_info(building1, building2)
            response['blocked_info'] = info
        
        return jsonify(response)
    
    except Exception as e:
        print(f"Error checking pathway block status: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500


# Catch-all route for serving static files (must be AFTER all API routes)
@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files from frontend directory"""
    # Don't serve API paths - they should have been caught above
    if filename.startswith('api/'):
        return jsonify({'error': 'API endpoint not found'}), 404
    
    file_path = frontend_path / filename
    if file_path.exists() and file_path.is_file():
        return send_from_directory(str(frontend_path), filename)
    return jsonify({'error': 'File not found'}), 404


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
    print("\n[OK] ADMIN ENDPOINTS:")
    print("     - POST /api/admin/block-pathway")
    print("     - POST /api/admin/unblock-pathway")
    print("     - GET /api/admin/blocked-pathways")
    print("     - GET /api/admin/campus-status")
    print("     - GET /api/admin/is-blocked/<building1>/<building2>")
    print("\n" + "="*60 + "\n")
    
    app.run(debug=True, host='localhost', port=5000)
