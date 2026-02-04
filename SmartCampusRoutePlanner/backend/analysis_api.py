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
    Analyze evacuation routes using BFS from a source building.
    NOW CONSIDERS BLOCKED PATHWAYS!
    
    Returns evacuation planning data including:
    - Distance layers from source (avoiding blocked pathways)
    - Buildings at each evacuation stage
    - Reachable buildings (considering blockages)
    - Buildings that became unreachable due to blockages
    """
    if source_id not in campus.buildings:
        return {'error': 'Invalid source building ID'}
    
    # If pathway_manager is provided, use temp graph without blocked pathways
    if pathway_manager:
        blocked_edges = _get_blocked_edges(campus, pathway_manager)
        analysis_campus = _create_temp_graph_without_blocked(campus, pathway_manager)
        has_blockages = len(blocked_edges) > 0
    else:
        analysis_campus = campus
        blocked_edges = []
        has_blockages = False
    
    bfs = BFSTraversal(analysis_campus)
    reachable, distances = bfs.traverse_from_source(source_id)
    
    # Group buildings by distance (evacuation layers)
    layers = {}
    for building_id in reachable:
        dist = distances[building_id]
        if dist not in layers:
            layers[dist] = []
        layers[dist].append({
            'id': building_id,
            'name': campus.get_building(building_id).name
        })
    
    # Create ordered evacuation stages
    evacuation_stages = [
        {
            'stage': distance,
            'description': f'Evacuation Wave {distance}' if distance > 0 else 'Evacuation Source',
            'buildings': sorted(layers[distance], key=lambda x: x['id']),
            'count': len(layers[distance])
        } for distance in sorted(layers.keys())
    ]
    
    # Find max distance
    max_distance = max(layers.keys()) if layers else 0
    
    # Find unreachable buildings
    all_buildings = set(campus.buildings.keys())
    unreachable = all_buildings - reachable
    
    result = {
        'source': {
            'id': source_id,
            'name': campus.get_building(source_id).name
        },
        'evacuation_stages': evacuation_stages,
        'reachable_count': len(reachable),
        'unreachable_count': len(unreachable),
        'max_distance': max_distance,
        'analysis_type': 'BFS Evacuation Planning',
        'blocked_pathways_count': len(blocked_edges),
        'considers_blockages': has_blockages
    }
    
    # Add blocked pathways info if any
    if has_blockages:
        result['blocked_pathways'] = [
            f"{campus.get_building(e[0]).name} ↔ {campus.get_building(e[1]).name}"
            for e in blocked_edges
        ]
        result['warning'] = f'{len(blocked_edges)} pathway(s) blocked - evacuation routes adjusted accordingly'
    
    if unreachable:
        result['unreachable_buildings'] = [
            {
                'id': b_id,
                'name': campus.get_building(b_id).name
            } for b_id in unreachable
        ]
        if has_blockages:
            result['critical_warning'] = f'⚠️ {len(unreachable)} building(s) ISOLATED due to blocked pathways!'
    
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
    uf = UnionFind(len(campus.buildings))
    
    # Create mapping between building IDs and Union-Find indices
    building_ids = sorted(campus.buildings.keys())
    id_to_index = {building_id: i for i, building_id in enumerate(building_ids)}
    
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
    
    # Find final components
    component_map = {}
    for i, building_id in enumerate(building_ids):
        root = uf.find(i)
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
