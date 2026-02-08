// Smart Campus Route Planner - Frontend JavaScript

// Building name mapping
const buildingNames = {
    '1': 'Main Gate',
    '2': 'Admin Office',
    '3': 'CSE Block',
    '4': 'Library',
    '5': 'Cafeteria',
    '6': 'ECE Block',
    '7': 'Sports Complex',
    '8': 'Hostel Block A',
    '9': 'Medical Center',
    '10': 'Parking Area'
};

// Building coordinates for map visualization (x, y) - Realistic Campus Layout
const buildingCoordinates = {
    '1': { x: 100, y: 250, type: 'junction' },      // Main Gate - left entrance
    '2': { x: 225, y: 150, type: 'admin' },         // Admin Office - near entrance
    '3': { x: 405, y: 125, type: 'classroom' },     // CSE Block - academic area
    '4': { x: 495, y: 200, type: 'facility' },      // Library - central
    '5': { x: 585, y: 275, type: 'facility' },      // Cafeteria - central
    '6': { x: 675, y: 175, type: 'classroom' },     // ECE Block - academic area
    '7': { x: 720, y: 325, type: 'facility' },      // Sports Complex - far right
    '8': { x: 495, y: 375, type: 'residential' },   // Hostel Block A - bottom
    '9': { x: 315, y: 325, type: 'facility' },      // Medical Center - accessible
    '10': { x: 180, y: 375, type: 'junction' }      // Parking Area - near entrance
};

// Building type colors
const buildingTypeColors = {
    'junction': '#FF6B6B',
    'admin': '#4ECDC4',
    'classroom': '#45B7D1',
    'facility': '#96CEB4',
    'residential': '#FFEAA7'
};

// DOM Elements
const startLocationSelect = document.getElementById('startLocation');
const destinationSelect = document.getElementById('destination');
const algorithmOptions = document.querySelectorAll('input[name="algorithm"]');
const findRouteBtn = document.getElementById('findRouteBtn');
const loadingSpinner = document.getElementById('loadingSpinner');
const errorAlert = document.getElementById('errorAlert');
const errorMessage = document.getElementById('errorMessage');
const successAlert = document.getElementById('successAlert');
const resultsContainer = document.getElementById('resultsContainer');
const welcomeContainer = document.getElementById('welcomeContainer');
const algoInfo = document.getElementById('algoInfo');
const mapContainer = document.getElementById('mapContainer');
const campusMapSVG = document.getElementById('campusMapSVG');

// API endpoint
const API_URL = 'http://localhost:5000/api';

// Pathway weights storage
let pathwayWeights = new Map();

// Algorithm information
const algoDescriptions = {
    dijkstra: {
        name: "Dijkstra's Algorithm",
        info: "Dijkstra: Guaranteed shortest path, explores all directions",
        description: "Dijkstra's algorithm explores all directions uniformly to guarantee the shortest path. It's ideal for single-source shortest path queries and works optimally with non-negative edge weights."
    },
    astar: {
        name: "A* Algorithm",
        info: "A*: Faster for point-to-point, uses heuristic guidance",
        description: "A* combines actual distance with heuristic estimates to guide the search toward the destination. It's faster than Dijkstra for point-to-point queries while still guaranteeing the optimal path."
    }
};

// Event Listeners
algorithmOptions.forEach(option => {
    option.addEventListener('change', () => {
        updateAlgorithmInfo();
    });
});

findRouteBtn.addEventListener('click', findRoute);

// Traffic Simulation Button
const simulateTrafficBtn = document.getElementById('simulateTrafficBtn');
if (simulateTrafficBtn) {
    simulateTrafficBtn.addEventListener('click', async () => {
        const timeSelect = document.getElementById('timeSelect');
        const trafficStatus = document.getElementById('trafficStatus');
        const selectedTime = timeSelect.value;
        
        try {
            simulateTrafficBtn.disabled = true;
            simulateTrafficBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Simulating...';
            trafficStatus.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Updating traffic...';
            
            // Call simulation API
            const response = await fetch(`${API_URL}/admin/simulate-time`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ time: selectedTime })
            });
            
            if (!response.ok) throw new Error('Failed to simulate traffic');
            
            const result = await response.json();
            
            // Reload pathway weights to get updated congestion
            await loadPathwayWeights();
            
            // Check if map is already visible (route has been found)
            const mapContainer = document.getElementById('mapContainer');
            if (mapContainer && !mapContainer.classList.contains('d-none')) {
                // Re-render the map with current route if exists
                renderCampusMap([]);
            }
            
            // Show success feedback
            const timeLabel = timeSelect.options[timeSelect.selectedIndex].text;
            trafficStatus.innerHTML = `<i class="fas fa-check-circle text-success"></i> ${timeLabel} applied`;
            
            // Brief flash to show something changed
            setTimeout(() => {
                trafficStatus.innerHTML = '<i class="fas fa-info-circle"></i> Red lines = High traffic (>40%)';
            }, 3000);
            
        } catch (error) {
            console.error('Traffic simulation error:', error);
            trafficStatus.innerHTML = '<i class="fas fa-exclamation-triangle text-danger"></i> Simulation failed';
        } finally {
            simulateTrafficBtn.disabled = false;
            simulateTrafficBtn.innerHTML = '<i class="fas fa-play"></i> Apply Traffic Simulation';
        }
    });
}

// Fetch pathway weights on load
async function loadPathwayWeights() {
    try {
        const response = await fetch(`${API_URL}/pathways`);
        const data = await response.json();
        
        if (data.pathways) {
            pathwayWeights.clear();
            data.pathways.forEach(pathway => {
                const key = getPathwayKey(pathway.from, pathway.to);
                pathwayWeights.set(key, {
                    distance: pathway.distance,
                    weight: pathway.weight,
                    congestion: pathway.congestion
                });
            });
            console.log('Loaded pathway weights:', pathwayWeights.size);
        }
    } catch (error) {
        console.error('Error loading pathway weights:', error);
    }
}

function getPathwayKey(from, to) {
    const minId = Math.min(from, to);
    const maxId = Math.max(from, to);
    return `${minId}-${maxId}`;
}

// Load pathway weights on page load
loadPathwayWeights();
// Update algorithm information display
function updateAlgorithmInfo() {
    const selectedAlgo = document.querySelector('input[name="algorithm"]:checked').value;
    algoInfo.textContent = algoDescriptions[selectedAlgo].info;
}

// Find Route function
async function findRoute() {
    // Validate inputs
    const startId = startLocationSelect.value;
    const destId = destinationSelect.value;
    const algorithm = document.querySelector('input[name="algorithm"]:checked').value;

    if (!startId || !destId) {
        showError('Please select both start location and destination');
        return;
    }

    if (startId === destId) {
        showError('Start and destination must be different!');
        return;
    }

    // Show loading state
    hideAlert();
    showLoading();

    try {
        // CRITICAL: Reload the map with fresh blocked pathway data BEFORE finding route
        // This ensures the visualization reflects current blocked pathways
        await renderCampusMap([]);
        
        // Make API call
        const response = await fetch(`${API_URL}/route?source=${startId}&destination=${destId}&algorithm=${algorithm}`);
        
        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();
        
        // Debug: Log the response data
        console.log('API Response:', data);
        console.log('Nodes Explored:', data.nodes_explored);

        if (data.error) {
            showError(data.error);
        } else {
            // Render the route on the updated map
            displayRoute(data, algorithm);
            showSuccess();
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to calculate route. Make sure the backend server is running on http://localhost:5000');
    } finally {
        hideLoading();
    }
}

// Display route results
function displayRoute(data, algorithm) {
    // Extract route data
    const distance = data.distance || 0;
    const path = data.path || [];
    const nodesExplored = data.nodes_explored || 10;
    const explorationOrder = data.exploration_order || [];
    const explorationNames = data.exploration_names || [];
    const totalNodes = 10;

    // Calculate estimated time (5 minutes per 100 meters)
    const estimatedTime = Math.round((distance / 100) * 5);

    // Update statistics
    document.getElementById('distanceValue').textContent = `${distance.toFixed(1)} m`;
    document.getElementById('timeValue').textContent = estimatedTime === 0 ? '0 min' : `${Math.floor(estimatedTime / 60)}:${String(estimatedTime % 60).padStart(2, '0')}`;
    document.getElementById('stopsValue').textContent = path.length;

    // Update algorithm info
    const algoData = algoDescriptions[algorithm];
    document.getElementById('algoUsed').textContent = algoData.name;
    document.getElementById('nodesExplored').textContent = `${nodesExplored}/${totalNodes}`;
    document.getElementById('algoDescription').textContent = algoData.description;
    
    // Display exploration order
    if (explorationNames.length > 0) {
        const explorationText = explorationNames.join(' → ');
        document.getElementById('explorationOrder').textContent = explorationText;
    } else {
        document.getElementById('explorationOrder').textContent = 'Not available';
    }

    // Build route timeline
    const routePath = document.getElementById('routePath');
    routePath.innerHTML = '';

    // Display warning if route was adjusted due to blocked pathways
    if (data.warning) {
        const warningHTML = `
            <div class="alert alert-warning" role="alert" style="margin-bottom: 1rem;">
                <i class="fas fa-exclamation-triangle"></i> <strong>Route Adjusted</strong><br>
                ${data.warning}<br>
                <small>Blocked pathways are shown as grey dotted lines on the map.</small>
            </div>
        `;
        routePath.innerHTML += warningHTML;
    }

    path.forEach((buildingId, index) => {
        const buildingName = buildingNames[buildingId];
        const isStart = index === 0;
        const isEnd = index === path.length - 1;

        let distance_text = '';
        if (index < path.length - 1) {
            // Get distance to next building from data if available
            const segmentDistance = data.segment_distances ? data.segment_distances[index] : 0;
            distance_text = segmentDistance > 0 ? `${segmentDistance.toFixed(1)}m to next` : '';
        }

        const stepHTML = `
            <div class="route-step">
                <div class="route-step-marker ${isStart ? 'start' : isEnd ? 'end' : ''}">
                    ${index + 1}
                </div>
                <div class="route-step-content">
                    <div class="route-step-building">
                        ${isStart ? '📍 START: ' : isEnd ? '🎯 END: ' : '→ '} ${buildingName}
                    </div>
                    ${distance_text ? `<div class="route-step-distance">${distance_text}</div>` : ''}
                </div>
            </div>
        `;

        routePath.innerHTML += stepHTML;
    });

    // Render campus map with the route highlighted
    renderCampusMap(path);

    // Show results and map, hide welcome
    welcomeContainer.classList.add('d-none');
    resultsContainer.classList.remove('d-none');
    mapContainer.classList.remove('d-none');
}

// Campus Map Visualization Functions
async function renderCampusMap(highlightPath = []) {
    const svg = document.getElementById('campusMapSVG');
    const edgesGroup = document.getElementById('edgesGroup');
    const pathHighlightGroup = document.getElementById('pathHighlightGroup');
    const nodesGroup = document.getElementById('nodesGroup');

    // Clear previous drawings
    edgesGroup.innerHTML = '';
    pathHighlightGroup.innerHTML = '';
    nodesGroup.innerHTML = '';

    // Fetch blocked pathways from the backend
    let blockedPathways = [];
    try {
        const blockedResponse = await fetch(`${API_URL}/admin/blocked-pathways`);
        const blockedData = await blockedResponse.json();
        
        if (blockedData.blocked_pathways) {
            const pathways = Array.isArray(blockedData.blocked_pathways) 
                ? blockedData.blocked_pathways 
                : Object.values(blockedData.blocked_pathways);
            
            blockedPathways = pathways.map(p => ({
                from: Math.min(p.building1_id, p.building2_id),
                to: Math.max(p.building1_id, p.building2_id)
            }));
        }
    } catch (error) {
        console.error('Error fetching blocked pathways:', error);
    }

    // Campus network edges - these are ALL possible pathways from backend
    const edges = [
        [1, 2],   // Main Gate to Admin Office - 80m
        [2, 3],   // Admin Office to CSE Block - 120m
        [3, 4],   // CSE Block to Library - 150m
        [4, 5],   // Library to Cafeteria - 180m
        [5, 6],   // Cafeteria to ECE Block - 200m
        [1, 3],   // Main Gate to CSE Block - 100m
        [2, 4],   // Admin Office to Library - 200m
        [3, 6],   // CSE Block to ECE Block - 250m
        [1, 10],  // Main Gate to Parking Area - 150m
        [10, 8],  // Parking Area to Hostel Block A - 200m
        [3, 9],   // CSE Block to Medical Center - 280m
        [2, 9],   // Admin Office to Medical Center - 220m
        [4, 9],   // Library to Medical Center - 180m
        [5, 7],   // Cafeteria to Sports Complex - 320m
        [6, 7],   // ECE Block to Sports Complex - 280m
        [5, 8]    // Cafeteria to Hostel Block A - 160m
    ];

    // Congestion threshold: pathways with >40% congestion show as red
    const HIGH_CONGESTION_THRESHOLD = 40;
    
    // Helper function to check if pathway is blocked
    const isBlocked = (from, to) => {
        const minId = Math.min(from, to);
        const maxId = Math.max(from, to);
        return blockedPathways.some(p => p.from === minId && p.to === maxId);
    };

    // Draw edges
    edges.forEach(([from, to]) => {
        const fromCoord = buildingCoordinates[from];
        const toCoord = buildingCoordinates[to];
        
        // Check if this pathway is blocked by admin
        const pathwayBlocked = isBlocked(from, to);
        
        // Get pathway weight data to check congestion
        const pathwayKey = getPathwayKey(from, to);
        const weightData = pathwayWeights.get(pathwayKey);
        
        // Determine if pathway has high traffic based on congestion threshold
        const hasHighTraffic = weightData && weightData.congestion > HIGH_CONGESTION_THRESHOLD;

        // Create straight line for pathway
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', fromCoord.x);
        line.setAttribute('y1', fromCoord.y);
        line.setAttribute('x2', toCoord.x);
        line.setAttribute('y2', toCoord.y);
        
        // Style based on whether pathway is blocked or has high traffic
        if (pathwayBlocked) {
            // Blocked pathway - show as dotted grey line
            line.setAttribute('class', 'edge blocked');
            line.setAttribute('stroke', '#9e9e9e');
            line.setAttribute('stroke-width', '5');
            line.setAttribute('stroke-opacity', '1');
            line.setAttribute('stroke-dasharray', '10,10');
        } else if (hasHighTraffic) {
            // High traffic pathway - show as orange/red
            line.setAttribute('class', 'edge traffic');
            line.setAttribute('stroke', '#ff9800');
            line.setAttribute('stroke-width', '4');
            line.setAttribute('stroke-opacity', '0.8');
        } else {
            // Normal pathway - show as blue with road-like appearance
            line.setAttribute('class', 'edge normal');
            line.setAttribute('stroke', '#64b5f6');
            line.setAttribute('stroke-width', '3.5');
            line.setAttribute('stroke-opacity', '0.7');
        }
        
        line.style.cursor = 'pointer';
        line.style.transition = 'stroke-width 0.2s, stroke-opacity 0.2s';
        
        // Add tooltip with weight information
        if (weightData) {
            const title = document.createElementNS('http://www.w3.org/2000/svg', 'title');
            const status = pathwayBlocked ? ' [BLOCKED]' : (hasHighTraffic ? ' [HIGH TRAFFIC]' : '');
            title.textContent = `${buildingNames[from]} ↔ ${buildingNames[to]}${status}\nDistance: ${weightData.distance}m\nCongestion: ${weightData.congestion}%\nEffective Weight: ${weightData.weight.toFixed(1)}m`;
            line.appendChild(title);
        }
        
        // Add hover effects
        line.addEventListener('mouseenter', function() {
            this.setAttribute('stroke-width', '7');
            this.setAttribute('stroke-opacity', '1');
        });
        
        line.addEventListener('mouseleave', function() {
            const isBlocked = this.classList.contains('blocked');
            const isTraffic = this.classList.contains('traffic');
            this.setAttribute('stroke-width', isBlocked || isTraffic ? '4' : '3.5');
            this.setAttribute('stroke-opacity', isBlocked ? '0.7' : (isTraffic ? '0.8' : '0.7'));
        });
        
        edgesGroup.appendChild(line);
    });

    // Draw highlighted path (route)
    if (highlightPath && highlightPath.length > 1) {
        // Safety check: verify route doesn't contain blocked pathways
        let routeContainsBlockedPath = false;
        for (let i = 0; i < highlightPath.length - 1; i++) {
            if (isBlocked(highlightPath[i], highlightPath[i + 1])) {
                console.error(`⚠️ WARNING: Route contains BLOCKED pathway ${highlightPath[i]} → ${highlightPath[i + 1]}`);
                routeContainsBlockedPath = true;
            }
        }
        
        // Draw route segments
        for (let i = 0; i < highlightPath.length - 1; i++) {
            const from = highlightPath[i];
            const to = highlightPath[i + 1];
            const fromCoord = buildingCoordinates[from];
            const toCoord = buildingCoordinates[to];
            
            // Check if this specific segment is blocked (shouldn't happen, but extra safety)
            const segmentBlocked = isBlocked(from, to);
            
            // Get pathway weight data
            const pathwayKey = getPathwayKey(from, to);
            const weightData = pathwayWeights.get(pathwayKey);

            const pathLine = document.createElementNS('http://www.w3.org/2000/svg', 'line');
            pathLine.setAttribute('x1', fromCoord.x);
            pathLine.setAttribute('y1', fromCoord.y);
            pathLine.setAttribute('x2', toCoord.x);
            pathLine.setAttribute('y2', toCoord.y);
            pathLine.setAttribute('class', 'highlight-path');
            // If segment is blocked (error case), show as RED instead of green
            pathLine.setAttribute('stroke', segmentBlocked ? '#ff0000' : '#4caf50');
            pathLine.setAttribute('stroke-width', '5');
            pathLine.setAttribute('stroke-opacity', '1');
            pathLine.setAttribute('filter', 'url(#glowPath)');
            pathLine.setAttribute('stroke-linecap', 'round');
            pathLine.style.cursor = 'pointer';
            pathLine.style.transition = 'stroke-width 0.2s';
            
            // Add detailed tooltip for path segments
            if (weightData) {
                const title = document.createElementNS('http://www.w3.org/2000/svg', 'title');
                const blockedWarning = segmentBlocked ? '\n⚠️ ERROR: This segment is BLOCKED!' : '';
                title.textContent = `✓ CHOSEN PATH\n${buildingNames[from]} → ${buildingNames[to]}\nDistance: ${weightData.distance}m\nCongestion: ${weightData.congestion}%\nEffective Weight: ${weightData.weight.toFixed(1)}m\n(This segment is part of the optimal route)${blockedWarning}`;
                pathLine.appendChild(title);
            }
            
            // Add hover effects for path segments
            pathLine.addEventListener('mouseenter', function() {
                this.setAttribute('stroke-width', '7');
            });
            
            pathLine.addEventListener('mouseleave', function() {
                this.setAttribute('stroke-width', '5');
            });

            pathHighlightGroup.appendChild(pathLine);
        }
        
        // If route contains blocked pathway, show alert to user
        if (routeContainsBlockedPath) {
            console.error('🚨 CRITICAL: Backend returned a route through blocked pathways!');
            alert('ERROR: The route contains blocked pathways. This should not happen. Please report this bug.');
        }
    }

    // Draw nodes (buildings)
    Object.keys(buildingCoordinates).forEach(buildingId => {
        const coord = buildingCoordinates[buildingId];
        const isInPath = highlightPath.includes(buildingId);

        // Create group for building
        const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
        g.setAttribute('class', 'building-node');
        g.setAttribute('data-building', buildingId);

        // Circle background
        const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        circle.setAttribute('cx', coord.x);
        circle.setAttribute('cy', coord.y);
        circle.setAttribute('r', isInPath ? '18' : '14');
        circle.setAttribute('class', isInPath ? 'node path-node' : 'node');
        circle.setAttribute('fill', isInPath ? '#4caf50' : buildingTypeColors[coord.type] || '#2196f3');
        circle.setAttribute('filter', 'url(#shadowNode)');
        circle.setAttribute('stroke', isInPath ? '#2e7d32' : '#fff');
        circle.setAttribute('stroke-width', isInPath ? '2' : '1.5');

        // Building number/label
        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', coord.x);
        text.setAttribute('y', coord.y + 1);
        text.setAttribute('text-anchor', 'middle');
        text.setAttribute('dy', '0.3em');
        text.setAttribute('class', 'node-label');
        text.setAttribute('fill', isInPath ? '#fff' : '#333');
        text.setAttribute('font-size', '12');
        text.setAttribute('font-weight', 'bold');
        text.textContent = buildingId;

        // Building name on hover (title)
        const title = document.createElementNS('http://www.w3.org/2000/svg', 'title');
        title.textContent = buildingNames[buildingId];

        g.appendChild(title);
        g.appendChild(circle);
        g.appendChild(text);

        // Add hover effects
        g.style.cursor = 'pointer';
        g.addEventListener('mouseenter', () => {
            circle.setAttribute('stroke-width', '2.5');
        });
        g.addEventListener('mouseleave', () => {
            circle.setAttribute('stroke-width', isInPath ? '2' : '1.5');
        });

        nodesGroup.appendChild(g);
    });
}

// Show/Hide Functions
function showLoading() {
    loadingSpinner.classList.remove('d-none');
    findRouteBtn.disabled = true;
}

function hideLoading() {
    loadingSpinner.classList.add('d-none');
    findRouteBtn.disabled = false;
}

function showError(message) {
    errorMessage.textContent = message;
    errorAlert.classList.remove('d-none');
    successAlert.classList.add('d-none');
}

function showSuccess() {
    successAlert.classList.remove('d-none');
    errorAlert.classList.add('d-none');
}

function hideAlert() {
    errorAlert.classList.add('d-none');
    successAlert.classList.add('d-none');
}

// Initialize
window.addEventListener('DOMContentLoaded', () => {
    updateAlgorithmInfo();
    // Check if backend is available
    checkBackendStatus();
});

// Check backend status
async function checkBackendStatus() {
    try {
        const response = await fetch(`${API_URL}/health`);
        if (!response.ok) {
            console.warn('Backend server is not running');
        }
    } catch (error) {
        console.warn('Backend server is not running. Please start it with: python api.py');
    }
}

// =============================================================================
// ADVANCED ANALYSIS FUNCTIONS
// =============================================================================

// Connect event listeners for advanced analysis buttons
document.getElementById('connectivityBtn').addEventListener('click', runConnectivityAnalysis);
document.getElementById('evacuationBtn').addEventListener('click', runEvacuationAnalysis);
document.getElementById('resilienceBtn').addEventListener('click', runResilienceAnalysis);
document.getElementById('unionFindBtn').addEventListener('click', runUnionFindAnalysis);

// Connectivity Analysis (DFS)
async function runConnectivityAnalysis() {
    try {
        showLoading();
        const response = await fetch(`${API_URL}/analysis/connectivity`);
        const data = await response.json();
        
        if (data.error) {
            showError(data.error);
            return;
        }
        
        // Display results
        displayAnalysisResults('Connectivity Analysis (DFS)', formatConnectivityResults(data));
        
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to perform connectivity analysis');
    } finally {
        hideLoading();
    }
}

// Evacuation Planning Analysis (BFS) - Find route to Main Gate
async function runEvacuationAnalysis() {
    // Get source building from current selection or ask user
    const source = startLocationSelect.value;
    if (!source) {
        showError('Please select your starting location first');
        return;
    }
    
    try {
        showLoading();
        const response = await fetch(`${API_URL}/analysis/evacuation?source=${source}`);
        const data = await response.json();
        
        if (data.error) {
            showError(data.error);
            return;
        }
        
        // Display results
        displayAnalysisResults('Evacuation Route to Main Gate (BFS)', formatEvacuationResults(data));
        
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to perform evacuation analysis');
    } finally {
        hideLoading();
    }
}

// Network Resilience Analysis (DFS)
async function runResilienceAnalysis() {
    try {
        showLoading();
        const response = await fetch(`${API_URL}/analysis/resilience`);
        const data = await response.json();
        
        if (data.error) {
            showError(data.error);
            return;
        }
        
        // Display results
        displayAnalysisResults('Network Resilience (DFS)', formatResilienceResults(data));
        
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to perform resilience analysis');
    } finally {
        hideLoading();
    }
}

// Union-Find Analysis
async function runUnionFindAnalysis() {
    try {
        showLoading();
        const response = await fetch(`${API_URL}/analysis/union-find`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ blocked_pathways: [] })
        });
        const data = await response.json();
        
        if (data.error) {
            showError(data.error);
            return;
        }
        
        // Display results
        displayAnalysisResults('Union-Find Component Analysis', formatUnionFindResults(data));
        
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to perform union-find analysis');
    } finally {
        hideLoading();
    }
}

// Display analysis results in the UI
function displayAnalysisResults(title, content) {
    const container = document.getElementById('analysisResultsContainer');
    const titleElement = document.getElementById('analysisTitle');
    const contentElement = document.getElementById('analysisContent');
    
    titleElement.textContent = title;
    contentElement.innerHTML = content;
    container.classList.remove('d-none');
    
    // Scroll to results
    container.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Format connectivity analysis results
function formatConnectivityResults(data) {
    let html = '<div class="analysis-results">';
    
    // Show blockage status
    if (data.considers_blockages && data.blocked_pathways_count > 0) {
        html += '<div class="alert alert-warning">';
        html += `<strong><i class="fas fa-exclamation-triangle"></i> ${data.blocked_pathways_count} Pathway(s) Currently Blocked:</strong><br>`;
        html += `<small>${data.blocked_pathways.join('<br>')}</small>`;
        html += '</div>';
    }
    
    // Summary
    html += '<div class="alert alert-info">';
    html += `<strong>Status:</strong> ${data.impact}<br>`;
    html += `<strong>Components:</strong> ${data.connected_components_count}<br>`;
    html += `<strong>Analysis:</strong> ${data.considers_blockages ? 'Reflects current blockages' : 'No blockages detected'}`;
    html += '</div>';
    
    // Connected Components
    if (data.connected_components && data.connected_components.length > 0) {
        html += '<h6><i class="fas fa-sitemap"></i> Connected Components:</h6>';
        data.connected_components.forEach((component, index) => {
            const alertClass = data.connected_components_count > 1 ? 'alert-danger' : 'alert-success';
            html += `<div class="alert ${alertClass} mb-2">`;
            html += `<strong>Component ${index + 1} (${component.size} buildings):</strong><br>`;
            html += `<small>${component.buildings.join(', ')}</small>`;
            html += `</div>`;
        });
    }
    
    html += '</div>';
    return html;
}

// Format evacuation analysis results
function formatEvacuationResults(data) {
    let html = '<div class="analysis-results">';
    
    // Check if already at exit
    if (data.already_at_exit) {
        html += '<div class="alert alert-success">';
        html += `<h5><i class="fas fa-check-circle"></i> ${data.message}</h5>`;
        html += `<p class="mb-0">No evacuation needed - you are at the campus exit point.</p>`;
        html += '</div>';
        html += '</div>';
        return html;
    }
    
    // Check if evacuation failed (Main Gate unreachable)
    if (data.evacuation_failed) {
        html += '<div class="alert alert-danger">';
        html += `<h5><i class="fas fa-exclamation-triangle"></i> ${data.error_message}</h5>`;
        html += '<p><strong>Recommended Action:</strong> Seek alternative exit or shelter in place until rescue arrives.</p>';
        html += '</div>';
        
        if (data.blocked_pathways && data.blocked_pathways.length > 0) {
            html += '<div class="alert alert-warning mt-2">';
            html += `<strong><i class="fas fa-road-barrier"></i> Blocked Pathways:</strong><br>`;
            html += `<small>${data.blocked_pathways.join('<br>')}</small>`;
            html += '</div>';
        }
        
        html += '</div>';
        return html;
    }
    
    // Show blockage status
    if (data.considers_blockages && data.blocked_pathways_count > 0) {
        html += '<div class="alert alert-warning">';
        html += `<strong><i class="fas fa-exclamation-triangle"></i> ${data.blocked_pathways_count} Pathway(s) Blocked:</strong><br>`;
        html += `<small>${data.blocked_pathways.join('<br>')}</small><br>`;
        html += `<small class="text-muted">${data.warning}</small>`;
        html += '</div>';
    }
    
    // Evacuation Route Summary
    html += '<div class="alert alert-info">';
    html += `<h6><i class="fas fa-route"></i> Evacuation Route to Main Gate</h6>`;
    html += `<strong>From:</strong> ${data.source.name}<br>`;
    html += `<strong>To:</strong> ${data.destination.name} (Campus Exit)<br>`;
    html += `<strong>Total Distance:</strong> ${data.total_distance} hop(s)<br>`;
    html += `<strong>Number of Steps:</strong> ${data.steps}`;
    html += '</div>';
    
    // Show evacuation path visually
    if (data.path_names && data.path_names.length > 0) {
        html += '<h6><i class="fas fa-map-marked-alt"></i> Evacuation Path:</h6>';
        html += '<div class="alert alert-light">';
        html += '<p class="mb-0" style="font-size: 0.95em;">';
        html += data.path_names.join(' <i class="fas fa-arrow-right text-success"></i> ');
        html += '</p>';
        html += '</div>';
    }
    
    // Step-by-step evacuation instructions
    if (data.evacuation_steps && data.evacuation_steps.length > 0) {
        html += '<h6><i class="fas fa-list-ol"></i> Step-by-Step Evacuation Instructions:</h6>';
        html += '<div class="table-responsive">';
        html += '<table class="table table-sm table-striped">';
        html += '<thead><tr><th style="width: 60px;">Step</th><th>From</th><th></th><th>To</th></tr></thead>';
        html += '<tbody>';
        data.evacuation_steps.forEach(step => {
            html += '<tr>';
            html += `<td><span class="badge bg-primary">${step.step}</span></td>`;
            html += `<td>${step.from.name}</td>`;
            html += `<td class="text-center"><i class="fas fa-arrow-right text-success"></i></td>`;
            html += `<td><strong>${step.to.name}</strong></td>`;
            html += '</tr>';
        });
        html += '</tbody></table>';
        html += '</div>';
        
        // Final step - exit campus
        html += '<div class="alert alert-success mt-2">';
        html += '<i class="fas fa-door-open"></i> <strong>Final Step:</strong> Exit campus through Main Gate to safety';
        html += '</div>';
    }
    
    html += '</div>';
    return html;
}

// Format resilience analysis results
function formatResilienceResults(data) {
    let html = '<div class="analysis-results">';
    
    // Show blockage status
    if (data.considers_blockages && data.blocked_pathways > 0) {
        html += '<div class="alert alert-warning">';
        html += `<strong><i class="fas fa-exclamation-triangle"></i> ${data.blocked_pathways} Pathway(s) Blocked:</strong><br>`;
        html += `<small>${data.blocked_pathways_list.join('<br>')}</small><br><br>`;
        html += `<strong>Impact:</strong> ${data.impact_description}`;
        html += '</div>';
    }
    
    // Resilience Score
    const scoreClass = data.resilience_score >= 70 ? 'success' : data.resilience_score >= 40 ? 'warning' : 'danger';
    html += `<div class="alert alert-${scoreClass}">`;
    html += `<h5><i class="fas fa-shield-alt"></i> Resilience Score: ${data.resilience_score.toFixed(2)}/100</h5>`;
    html += `<p class="mb-0 small">${data.risk_assessment}</p>`;
    html += '</div>';
    
    // Network Metrics
    html += '<h6><i class="fas fa-chart-line"></i> Network Metrics:</h6>';
    html += '<div class="row">';
    html += `<div class="col-md-6 mb-2"><strong>Total Pathways:</strong> ${data.total_pathways}</div>`;
    html += `<div class="col-md-6 mb-2"><strong>Active Pathways:</strong> <span class="text-success">${data.active_pathways}</span></div>`;
    html += `<div class="col-md-6 mb-2"><strong>Blocked Pathways:</strong> <span class="text-danger">${data.blocked_pathways}</span></div>`;
    html += `<div class="col-md-6 mb-2"><strong>Avg Connections:</strong> ${data.avg_connections_per_building}</div>`;
    html += `<div class="col-md-6 mb-2"><strong>Connected:</strong> ${data.is_connected ? '✓ Yes' : '✗ No'}</div>`;
    html += `<div class="col-md-6 mb-2"><strong>Connectivity:</strong> ${data.vulnerability_assessment.connectivity_level}</div>`;
    html += '</div>';
    html += '<hr>';
    
    // Critical Infrastructure
    if (data.critical_infrastructure && data.critical_infrastructure.length > 0) {
        html += '<h6 class="text-info"><i class="fas fa-building"></i> Important Hubs:</h6>';
        html += '<ul class="list-group">';
        data.critical_infrastructure.forEach(item => {
            let badgeClass = 'danger';
            if (item.risk_level === 'MEDIUM') badgeClass = 'warning';
            if (item.risk_level === 'LOW') badgeClass = 'success';
            
            html += `<li class="list-group-item">`;
            html += `<div class="d-flex justify-content-between align-items-center">`;
            html += `<span>${item.building} (${item.connections} connections)</span>`;
            html += `<span class="badge bg-${badgeClass}">${item.risk_level}</span>`;
            html += `</div>`;
            html += `<small class="text-muted">${item.reason}</small>`;
            html += `</li>`;
        });
        html += '</ul>';
    } else {
        html += '<div class="alert alert-info">No major hub buildings identified</div>';
    }
    
    html += '</div>';
    return html;
}

// Format union-find analysis results
function formatUnionFindResults(data) {
    let html = '<div class="analysis-results">';
    
    // Summary
    html += '<div class="alert alert-info">';
    html += `<strong>Total Buildings:</strong> ${data.total_buildings}<br>`;
    html += `<strong>Total Pathways:</strong> ${data.total_pathways}<br>`;
    html += `<strong>Final Components:</strong> ${data.final_components}`;
    html += '</div>';
    
    // Connection status
    if (data.final_components === 1) {
        html += '<div class="alert alert-success">';
        html += '<strong><i class="fas fa-check-circle"></i> Status:</strong> Campus is fully connected - all buildings are reachable';
        html += '</div>';
    } else {
        html += '<div class="alert alert-warning">';
        html += `<strong><i class="fas fa-exclamation-triangle"></i> Status:</strong> Campus has ${data.final_components} separate zones`;
        html += '</div>';
    }
    
    // Components
    if (data.component_details && data.component_details.length > 0) {
        html += '<h6><i class="fas fa-project-diagram"></i> Connected Components:</h6>';
        data.component_details.forEach((component) => {
            const alertClass = data.final_components > 1 ? 'alert-warning' : 'alert-success';
            html += `<div class="alert ${alertClass} mb-2">`;
            html += `<strong>Component ${component.id} (${component.size} buildings):</strong><br>`;
            html += `<small>${component.buildings.join(', ')}</small>`;
            html += `</div>`;
        });
    }
    
    // Pathway Addition Sequence
    if (data.pathway_sequence && data.pathway_sequence.length > 0) {
        html += '<hr>';
        html += '<h6><i class="fas fa-route"></i> Pathway Addition Sequence:</h6>';
        html += '<div class="table-responsive" style="max-height: 300px; overflow-y: auto;">';
        html += '<table class="table table-sm table-striped">';
        html += '<thead><tr><th>Step</th><th>Pathway Added</th><th>Redundant?</th><th>Components</th></tr></thead>';
        html += '<tbody>';
        data.pathway_sequence.forEach(item => {
            const redundantBadge = item.was_redundant 
                ? '<span class="badge bg-secondary">Yes</span>' 
                : '<span class="badge bg-primary">No</span>';
            html += '<tr>';
            html += `<td>${item.step}</td>`;
            html += `<td><small>${item.pathway}</small></td>`;
            html += `<td>${redundantBadge}</td>`;
            html += `<td>${item.components_after}</td>`;
            html += '</tr>';
        });
        html += '</tbody></table>';
        html += '</div>';
    }
    
    // Components History
    if (data.components_history && data.components_history.length > 0) {
        html += '<hr>';
        html += '<h6><i class="fas fa-history"></i> Component Merge History:</h6>';
        html += '<div class="list-group" style="max-height: 200px; overflow-y: auto;">';
        data.components_history.forEach(item => {
            html += `<div class="list-group-item">`;
            html += `<strong>Step ${item.step}:</strong> ${item.description} `;
            html += `<span class="badge bg-info">${item.num_components} components</span>`;
            html += `</div>`;
        });
        html += '</div>';
    }
    
    // Efficiency Note
    html += '<div class="alert alert-info mt-3">';
    html += '<strong><i class="fas fa-bolt"></i> Performance:</strong><br>';
    html += data.efficiency_note || 'Union-Find uses path compression and union by rank for near O(1) operations';
    html += '</div>';
    
    html += '</div>';
    return html;
}
