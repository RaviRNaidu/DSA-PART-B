/**
 * API Communication Module
 * Handles all backend API calls
 */

const API_BASE = 'http://localhost:5000/api';

/**
 * Get all buildings
 */
async function apiGetBuildings() {
    try {
        const response = await fetch(`${API_BASE}/buildings`);
        if (!response.ok) throw new Error('API error');
        return await response.json();
    } catch (error) {
        console.error('Error fetching buildings:', error);
        return [];
    }
}

/**
 * Get shortest path between two buildings
 */
async function apiGetShortestPath(sourceId, destId, algorithm = 'dijkstra') {
    try {
        const response = await fetch(`${API_BASE}/shortest-path`, {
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
        
        if (!response.ok) throw new Error('API error');
        return await response.json();
    } catch (error) {
        console.error('Error getting shortest path:', error);
        throw error;
    }
}

/**
 * Get graph statistics
 */
async function apiGetGraphStatistics() {
    try {
        const response = await fetch(`${API_BASE}/graph-stats`);
        if (!response.ok) throw new Error('API error');
        return await response.json();
    } catch (error) {
        console.error('Error getting graph statistics:', error);
        return { vertices: 0, edges: 0 };
    }
}

/**
 * Update congestion on a pathway
 */
async function apiUpdateCongestion(building1Id, building2Id, congestionLevel) {
    try {
        const response = await fetch(`${API_BASE}/update-congestion`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                building1: building1Id,
                building2: building2Id,
                congestion: congestionLevel
            })
        });
        
        if (!response.ok) throw new Error('API error');
        return await response.json();
    } catch (error) {
        console.error('Error updating congestion:', error);
        throw error;
    }
}
