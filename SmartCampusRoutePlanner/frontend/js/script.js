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

// Building coordinates for map visualization (x, y)
const buildingCoordinates = {
    '1': { x: 150, y: 100, type: 'junction' },      // Main Gate
    '2': { x: 300, y: 80, type: 'admin' },          // Admin Office
    '3': { x: 250, y: 200, type: 'classroom' },     // CSE Block
    '4': { x: 450, y: 150, type: 'facility' },      // Library
    '5': { x: 500, y: 280, type: 'facility' },      // Cafeteria
    '6': { x: 600, y: 120, type: 'classroom' },     // ECE Block
    '7': { x: 700, y: 300, type: 'facility' },      // Sports Complex
    '8': { x: 450, y: 380, type: 'residential' },   // Hostel Block A
    '9': { x: 150, y: 350, type: 'facility' },      // Medical Center
    '10': { x: 750, y: 420, type: 'junction' }      // Parking Area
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
        // Make API call
        const response = await fetch(`${API_URL}/route?source=${startId}&destination=${destId}&algorithm=${algorithm}`);
        
        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();

        if (data.error) {
            showError(data.error);
        } else {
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

    // Build route timeline
    const routePath = document.getElementById('routePath');
    routePath.innerHTML = '';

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
function renderCampusMap(highlightPath = []) {
    const svg = document.getElementById('campusMapSVG');
    const edgesGroup = document.getElementById('edgesGroup');
    const pathHighlightGroup = document.getElementById('pathHighlightGroup');
    const nodesGroup = document.getElementById('nodesGroup');

    // Clear previous drawings
    edgesGroup.innerHTML = '';
    pathHighlightGroup.innerHTML = '';
    nodesGroup.innerHTML = '';

    // Campus network edges (connections between buildings)
    const edges = [
        [1, 2], [1, 3], [1, 9], [1, 10],
        [2, 3], [2, 6],
        [3, 4], [3, 5], [3, 6],
        [4, 6], [4, 7],
        [5, 7], [5, 8],
        [7, 10], [8, 9], [9, 10]
    ];

    // Traffic-affected edges (example set)
    const trafficEdges = [[1, 9], [5, 8], [7, 10]];

    // Draw edges
    edges.forEach(([from, to]) => {
        const fromCoord = buildingCoordinates[from];
        const toCoord = buildingCoordinates[to];
        
        // Check if this edge has traffic
        const hasTraffic = trafficEdges.some(([a, b]) => 
            (a === from && b === to) || (a === to && b === from)
        );

        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', fromCoord.x);
        line.setAttribute('y1', fromCoord.y);
        line.setAttribute('x2', toCoord.x);
        line.setAttribute('y2', toCoord.y);
        line.setAttribute('class', `edge ${hasTraffic ? 'traffic' : 'normal'}`);
        line.setAttribute('stroke', hasTraffic ? '#ff5252' : '#64b5f6');
        line.setAttribute('stroke-width', hasTraffic ? '3' : '2.5');
        line.setAttribute('stroke-opacity', hasTraffic ? '0.8' : '0.6');
        line.setAttribute('fill', 'none');

        edgesGroup.appendChild(line);
    });

    // Draw highlighted path
    if (highlightPath && highlightPath.length > 1) {
        for (let i = 0; i < highlightPath.length - 1; i++) {
            const from = highlightPath[i];
            const to = highlightPath[i + 1];
            const fromCoord = buildingCoordinates[from];
            const toCoord = buildingCoordinates[to];

            const pathLine = document.createElementNS('http://www.w3.org/2000/svg', 'line');
            pathLine.setAttribute('x1', fromCoord.x);
            pathLine.setAttribute('y1', fromCoord.y);
            pathLine.setAttribute('x2', toCoord.x);
            pathLine.setAttribute('y2', toCoord.y);
            pathLine.setAttribute('class', 'highlight-path');
            pathLine.setAttribute('stroke', '#4caf50');
            pathLine.setAttribute('stroke-width', '4');
            pathLine.setAttribute('stroke-opacity', '1');
            pathLine.setAttribute('fill', 'none');
            pathLine.setAttribute('filter', 'url(#glowPath)');
            pathLine.setAttribute('stroke-linecap', 'round');

            pathHighlightGroup.appendChild(pathLine);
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
