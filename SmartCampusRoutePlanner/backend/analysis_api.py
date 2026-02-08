"""
Analysis API - BFS/DFS/Union-Find Operations for Frontend
==========================================================

This module provides API-friendly functions that return JSON-serializable
data for frontend display.
"""

from typing import Dict, List, Any, Set, Tuple
from algorithms.graph import CampusGraph
from algorithms.bfs_dfs import BFSTraversal, DFSTraversal
from algorithms.union_find import UnionFind
import copy


def _get_blocked_edges(campus: CampusGraph, pathway_manager) -> List[Tuple[int, int]]:
    """
    Helper function to get list of currently blocked pathway edges.
    Returns list of (building1_id, building2_id) tuples.
    """
    blocked_edges = []
    for building_id in campus.adjacency_list:
        for edge in campus.adjacency_list[building_id]:
            if pathway_manager.is_pathway_blocked(building_id, edge.destination.id):
                # Store as sorted tuple to avoid duplicates
                edge_tuple = tuple(sorted([building_id, edge.destination.id]))
                if edge_tuple not in blocked_edges:
                    blocked_edges.append(edge_tuple)
    return blocked_edges


def _create_temp_graph_without_blocked(campus: CampusGraph, pathway_manager) -> CampusGraph:
    """
    Create a temporary copy of the graph with blocked pathways removed.
    This allows analysis to reflect current campus state.
    """
    # Create a deep copy of the campus graph
    temp_campus = CampusGraph()
    
    # Copy all buildings
    for building_id, building in campus.buildings.items():
        temp_campus.buildings[building_id] = building
    
    # Copy only non-blocked edges
    for building_id in campus.adjacency_list:
        temp_campus.adjacency_list[building_id] = []
        for edge in campus.adjacency_list[building_id]:
            if not pathway_manager.is_pathway_blocked(building_id, edge.destination.id):
                temp_campus.adjacency_list[building_id].append(edge)
    
    return temp_campus


def analyze_connectivity(campus: CampusGraph, pathway_manager=None) -> Dict[str, Any]:
    """
    Analyze campus connectivity using DFS to find connected components.
    NOW CONSIDERS BLOCKED PATHWAYS!
    
    Returns how many separate zones exist and which buildings are in each zone.
    With blocked pathways, campus might split into isolated components.
    """
    # If pathway_manager is provided, use temp graph without blocked pathways
    if pathway_manager:
        blocked_edges = _get_blocked_edges(campus, pathway_manager)
        analysis_campus = _create_temp_graph_without_blocked(campus, pathway_manager)
        has_blockages = len(blocked_edges) > 0
    else:
        analysis_campus = campus
        blocked_edges = []
        has_blockages = False
    
    dfs = DFSTraversal(analysis_campus)
    is_connected = dfs.is_connected()
    
    result = {
        'is_connected': is_connected,
        'analysis_type': 'DFS Connectivity Analysis',
        'blocked_pathways_count': len(blocked_edges),
        'considers_blockages': has_blockages
    }
    
    # Add blocked pathways info if any
    if has_blockages:
        result['blocked_pathways'] = [
            f"{campus.get_building(e[0]).name} ↔ {campus.get_building(e[1]).name}"
            for e in blocked_edges
        ]
        result['warning'] = f'{len(blocked_edges)} pathway(s) currently blocked'
    
    if not is_connected:
        components = dfs.get_connected_components()
        result['connected_components_count'] = len(components)
        result['connected_components'] = [
            {
                'id': i + 1,
                'buildings': [campus.get_building(b_id).name for b_id in component],
                'size': len(component)
            } for i, component in enumerate(components)
        ]
        result['impact'] = f'CRITICAL: Campus split into {len(components)} isolated zones due to blockages!' if has_blockages else f'Campus has {len(components)} separate components'
    else:
        result['connected_components_count'] = 1
        result['connected_components'] = [
            {
                'id': 1,
                'buildings': [campus.get_building(b_id).name for b_id in campus.buildings.keys()],
                'size': len(campus.buildings)
            }
        ]
        result['impact'] = 'Campus remains fully connected despite blockages' if has_blockages else 'Campus is fully connected'
    
    return result


def analyze_evacuation(campus: CampusGraph, source_id: int, pathway_manager=None) -> Dict[str, Any]:
    """
    Analyze evacuation route from current location to Main Gate (exit point).
    NOW CONSIDERS BLOCKED PATHWAYS!
    
    Returns evacuation planning data including:
    - Evacuation path from source to Main Gate (Building 1)
    - Step-by-step directions to exit campus
    - Total distance to safety
    - Alternative if Main Gate is unreachable
    """
    if source_id not in campus.buildings:
        return {'error': 'Invalid source building ID'}
    
    # Main Gate is Building 1 (the campus entry/exit point)
    MAIN_GATE_ID = 1
    
    # If already at Main Gate, no evacuation needed
    if source_id == MAIN_GATE_ID:
        return {
            'source': {
                'id': source_id,
                'name': campus.get_building(source_id).name
            },
            'destination': {
                'id': MAIN_GATE_ID,
                'name': campus.get_building(MAIN_GATE_ID).name
            },
            'already_at_exit': True,
            'message': '✅ You are already at the Main Gate (campus exit)',
            'evacuation_path': [source_id],
            'path_names': [campus.get_building(source_id).name],
            'total_distance': 0,
            'steps': 0,
            'analysis_type': 'BFS Evacuation to Main Gate',
            'blocked_pathways_count': 0,
            'considers_blockages': False
        }
    
    # If pathway_manager is provided, use temp graph without blocked pathways
    if pathway_manager:
        blocked_edges = _get_blocked_edges(campus, pathway_manager)
        analysis_campus = _create_temp_graph_without_blocked(campus, pathway_manager)
        has_blockages = len(blocked_edges) > 0
    else:
        analysis_campus = campus
        blocked_edges = []
        has_blockages = False
    
    # Use BFS to find path from source to Main Gate
    bfs = BFSTraversal(analysis_campus)
    reachable_info = bfs.get_reachable_vertices(source_id)
    
    # Check if Main Gate is reachable
    if MAIN_GATE_ID not in reachable_info:
        # Main Gate not reachable - critical evacuation failure
        result = {
            'source': {
                'id': source_id,
                'name': campus.get_building(source_id).name
            },
            'destination': {
                'id': MAIN_GATE_ID,
                'name': campus.get_building(MAIN_GATE_ID).name
            },
            'evacuation_failed': True,
            'error_message': '🚨 CRITICAL: Main Gate is unreachable from your location!',
            'analysis_type': 'BFS Evacuation to Main Gate',
            'blocked_pathways_count': len(blocked_edges),
            'considers_blockages': has_blockages
        }
        
        if has_blockages:
            result['blocked_pathways'] = [
                f"{campus.get_building(e[0]).name} ↔ {campus.get_building(e[1]).name}"
                for e in blocked_edges
            ]
            result['warning'] = 'Main Gate unreachable due to blocked pathways. Seek alternative exit or shelter in place.'
        
        return result
    
    # Extract evacuation path to Main Gate
    distance, path = reachable_info[MAIN_GATE_ID]
    
    # Build step-by-step evacuation instructions
    evacuation_steps = []
    for i in range(len(path) - 1):
        from_id = path[i]
        to_id = path[i + 1]
        from_name = campus.get_building(from_id).name
        to_name = campus.get_building(to_id).name
        evacuation_steps.append({
            'step': i + 1,
            'from': {'id': from_id, 'name': from_name},
            'to': {'id': to_id, 'name': to_name},
            'instruction': f"Move from {from_name} to {to_name}"
        })
    
    result = {
        'source': {
            'id': source_id,
            'name': campus.get_building(source_id).name
        },
        'destination': {
            'id': MAIN_GATE_ID,
            'name': campus.get_building(MAIN_GATE_ID).name
        },
        'evacuation_path': path,
        'path_names': [campus.get_building(bid).name for bid in path],
        'total_distance': distance,
        'steps': len(evacuation_steps),
        'evacuation_steps': evacuation_steps,
        'analysis_type': 'BFS Evacuation to Main Gate',
        'blocked_pathways_count': len(blocked_edges),
        'considers_blockages': has_blockages,
        'success': True
    }
    
    # Add blocked pathways info if any
    if has_blockages:
        result['blocked_pathways'] = [
            f"{campus.get_building(e[0]).name} ↔ {campus.get_building(e[1]).name}"
            for e in blocked_edges
        ]
        result['warning'] = f'{len(blocked_edges)} pathway(s) blocked - evacuation route avoids blocked pathways'
    
    return result


def analyze_network_resilience(campus: CampusGraph, pathway_manager=None) -> Dict[str, Any]:
    """
    Analyze network resilience - what happens if critical components fail.
    NOW CONSIDERS BLOCKED PATHWAYS!
    
    Returns analysis of:
    - Network resilience with current blockages
    - Impact of blocked pathways on network strength
    - Vulnerability assessment
    """
    # If pathway_manager is provided, use temp graph without blocked pathways
    if pathway_manager:
        blocked_edges = _get_blocked_edges(campus, pathway_manager)
        analysis_campus = _create_temp_graph_without_blocked(campus, pathway_manager)
        has_blockages = len(blocked_edges) > 0
    else:
        analysis_campus = campus
        blocked_edges = []
        has_blockages = False
    
    dfs = DFSTraversal(analysis_campus)
    
    # Calculate metrics from the analysis graph (with blockages applied)
    total_buildings = len(campus.buildings)
    active_pathways = sum(len(edges) for edges in analysis_campus.adjacency_list.values()) // 2
    blocked_pathways = len(blocked_edges)
    total_pathways = active_pathways + blocked_pathways
    
    # Calculate average connectivity
    avg_connections = (active_pathways * 2) / total_buildings if total_buildings > 0 else 0
    
    # Calculate resilience score based on connectivity
    # Penalty for blocked pathways
    max_possible_connections = (total_buildings * (total_buildings - 1)) / 2
    connectivity_ratio = (active_pathways / max_possible_connections * 100) if max_possible_connections > 0 else 0
    
    # Resilience score (0-100) - reduced by blockages
    base_resilience = min(100, connectivity_ratio * 2)
    
    # Apply blockage penalty (up to 30 points)
    blockage_penalty = (blocked_pathways / total_pathways * 30) if total_pathways > 0 else 0
    resilience_score = max(0, base_resilience - blockage_penalty)
    
    # Check connectivity
    is_connected = dfs.is_connected()
    
    # Assess risk
    if resilience_score >= 70:
        risk_assessment = 'Low Risk - Strong network redundancy'
    elif resilience_score >= 40:
        risk_assessment = 'Medium Risk - Some vulnerabilities exist'
    else:
        risk_assessment = 'High Risk - Critical infrastructure dependency'
    
    # Find critical buildings (high connectivity hubs)
    critical_infrastructure = []
    for building_id in analysis_campus.buildings:
        connections = len(analysis_campus.adjacency_list.get(building_id, []))
        if connections >= 3:  # Buildings with 3+ connections are critical hubs
            if connections >= 4:
                risk_level = 'HIGH'
                reason = 'Major hub - failure would severely impact network'
            else:
                risk_level = 'MEDIUM'
                reason = 'Important connection point'
            
            critical_infrastructure.append({
                'building': campus.get_building(building_id).name,
                'connections': connections,
                'risk_level': risk_level,
                'reason': reason
            })
    
    # Sort by connections (most critical first)
    critical_infrastructure.sort(key=lambda x: x['connections'], reverse=True)
    
    result = {
        'resilience_score': resilience_score,
        'total_pathways': total_pathways,
        'active_pathways': active_pathways,
        'blocked_pathways': blocked_pathways,
        'avg_connections_per_building': round(avg_connections, 2),
        'is_connected': is_connected,
        'risk_assessment': risk_assessment,
        'critical_infrastructure': critical_infrastructure,
        'vulnerability_assessment': {
            'connectivity_level': 'Strong' if avg_connections >= 3 else 'Moderate' if avg_connections >= 2 else 'Weak',
            'has_single_points_of_failure': len(critical_infrastructure) > 0
        },
        'analysis_type': 'DFS Network Resilience',
        'considers_blockages': has_blockages
    }
    
    # Add blocked pathways impact
    if has_blockages:
        result['blocked_pathways_list'] = [
            f"{campus.get_building(e[0]).name} ↔ {campus.get_building(e[1]).name}"
            for e in blocked_edges
        ]
        result['impact_description'] = (
            f'Network resilience reduced by {blockage_penalty:.1f} points due to {blocked_pathways} blocked pathway(s). '
            f'Score: {resilience_score:.1f}/100 (would be {base_resilience:.1f}/100 without blockages)'
        )
    
    return result


def analyze_union_find(campus: CampusGraph) -> Dict[str, Any]:
    """
    Demonstrate Union-Find data structure for dynamic connectivity queries.
    
    Shows how Union-Find efficiently tracks which buildings are connected
    through a series of pathway additions.
    """
    # NOTE: UnionFind uses 1-based indexing (1 to n), not 0-based!
    uf = UnionFind(len(campus.buildings))
    
    # Create mapping between building IDs and Union-Find indices (1-based)
    building_ids = sorted(campus.buildings.keys())
    id_to_index = {building_id: i + 1 for i, building_id in enumerate(building_ids)}
    
    # Track pathway addition sequence
    pathway_additions = []
    components_history = []
    
    # Record initial state (all buildings separate)
    components_history.append({
        'step': 0,
        'description': 'Initial state - all buildings isolated',
        'num_components': len(building_ids)
    })
    
    # Process each edge
    step = 1
    processed_edges = set()
    
    for building_id in campus.adjacency_list:
        for edge in campus.adjacency_list[building_id]:
            # Create canonical edge representation to avoid duplicates
            edge_tuple = tuple(sorted([building_id, edge.destination.id]))
            
            if edge_tuple not in processed_edges:
                processed_edges.add(edge_tuple)
                
                idx1 = id_to_index[building_id]
                idx2 = id_to_index[edge.destination.id]
                
                # Check if already connected
                were_connected = uf.find(idx1) == uf.find(idx2)
                
                # Union the components
                uf.union(idx1, idx2)
                
                pathway_additions.append({
                    'step': step,
                    'pathway': f"{campus.get_building(building_id).name} ↔ {campus.get_building(edge.destination.id).name}",
                    'was_redundant': were_connected,
                    'components_after': uf.get_number_of_components()
                })
                
                if not were_connected:
                    components_history.append({
                        'step': step,
                        'description': f"Connected {campus.get_building(building_id).name} and {campus.get_building(edge.destination.id).name}",
                        'num_components': uf.get_number_of_components()
                    })
                
                step += 1
    
    # Find final components using correct 1-based indexing
    component_map = {}
    for building_id in building_ids:
        idx = id_to_index[building_id]  # Get 1-based index
        root = uf.find(idx)
        if root not in component_map:
            component_map[root] = []
        component_map[root].append(campus.get_building(building_id).name)
    
    final_components = [
        {
            'id': i + 1,
            'buildings': sorted(buildings),
            'size': len(buildings)
        } for i, buildings in enumerate(component_map.values())
    ]
    
    return {
        'total_buildings': len(building_ids),
        'total_pathways': len(processed_edges),
        'final_components': uf.get_number_of_components(),
        'component_details': final_components,
        'pathway_sequence': pathway_additions,
        'components_history': components_history,
        'analysis_type': 'Union-Find Dynamic Connectivity',
        'efficiency_note': f'Union-Find processes {len(processed_edges)} operations in near O(1) amortized time per operation'
    }
