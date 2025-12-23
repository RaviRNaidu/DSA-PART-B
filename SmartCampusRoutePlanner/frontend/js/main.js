/**
 * Main JavaScript Application
 * Handles user interactions and coordinates between frontend and backend
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize the application
    console.log('Smart Campus Route Planner - Initializing...');
    
    // Load buildings and populate dropdowns
    loadBuildings();
    
    // Setup event listeners
    setupEventListeners();
    
    // Load and display graph statistics
    loadGraphStatistics();
});

/**
 * Load buildings from backend and populate dropdown menus
 */
async function loadBuildings() {
    try {
        const buildings = await apiGetBuildings();
        
        const sourceSelect = document.getElementById('source-building');
        const destSelect = document.getElementById('dest-building');
        
        buildings.forEach(building => {
            const option1 = document.createElement('option');
            option1.value = building.id;
            option1.textContent = `${building.name} (${building.type})`;
            sourceSelect.appendChild(option1);
            
            const option2 = document.createElement('option');
            option2.value = building.id;
            option2.textContent = `${building.name} (${building.type})`;
            destSelect.appendChild(option2);
        });
        
        console.log(`Loaded ${buildings.length} buildings`);
    } catch (error) {
        console.error('Error loading buildings:', error);
        displayError('Failed to load buildings');
    }
}

/**
 * Setup event listeners for user interactions
 */
function setupEventListeners() {
    document.getElementById('find-route-btn').addEventListener('click', handleFindRoute);
    
    // Allow Enter key in selects
    document.getElementById('source-building').addEventListener('change', validateSelection);
    document.getElementById('dest-building').addEventListener('change', validateSelection);
}

/**
 * Validate that both source and destination are selected
 */
function validateSelection() {
    const source = document.getElementById('source-building').value;
    const dest = document.getElementById('dest-building').value;
    const button = document.getElementById('find-route-btn');
    
    button.disabled = !source || !dest;
}

/**
 * Handle Find Route button click
 */
async function handleFindRoute() {
    const sourceId = parseInt(document.getElementById('source-building').value);
    const destId = parseInt(document.getElementById('dest-building').value);
    const algorithm = document.getElementById('algorithm').value;
    
    if (!sourceId || !destId) {
        displayError('Please select both source and destination');
        return;
    }
    
    if (sourceId === destId) {
        displayError('Source and destination must be different');
        return;
    }
    
    try {
        // Show loading state
        setLoading(true);
        const startTime = performance.now();
        
        // Call backend API
        const result = await apiGetShortestPath(sourceId, destId, algorithm);
        
        const endTime = performance.now();
        const executionTime = (endTime - startTime).toFixed(2);
        
        // Display results
        displayResults(result, executionTime);
        
        // Update statistics
        document.getElementById('stat-time').textContent = `${executionTime}ms`;
        
        setLoading(false);
    } catch (error) {
        console.error('Error finding route:', error);
        displayError('Failed to find route');
        setLoading(false);
    }
}

/**
 * Display route results
 */
function displayResults(result, executionTime) {
    const resultsDiv = document.getElementById('route-results');
    
    if (result.distance === Infinity) {
        resultsDiv.innerHTML = '<p style="color: red;">❌ No route found between selected buildings</p>';
        return;
    }
    
    let pathText = result.path.map(id => {
        // Map building ID to name (would normally fetch from backend)
        return `Building ${id}`;
    }).join(' → ');
    
    resultsDiv.innerHTML = `
        <div class="route-info">
            <strong>Shortest Distance:</strong>
            <span class="route-distance">${result.distance.toFixed(2)} meters</span>
            
            <strong>Route:</strong>
            <div class="route-path">${pathText}</div>
            
            <strong>Number of Stops:</strong>
            <span>${result.path.length} buildings</span>
            
            <strong>Algorithm Execution Time:</strong>
            <span>${executionTime}ms</span>
        </div>
    `;
}

/**
 * Display error message
 */
function displayError(message) {
    const resultsDiv = document.getElementById('route-results');
    resultsDiv.innerHTML = `<p style="color: red;">⚠️ ${message}</p>`;
}

/**
 * Load and display graph statistics
 */
async function loadGraphStatistics() {
    try {
        const stats = await apiGetGraphStatistics();
        document.getElementById('stat-buildings').textContent = stats.vertices;
        document.getElementById('stat-pathways').textContent = stats.edges;
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

/**
 * Toggle loading state
 */
function setLoading(loading) {
    const container = document.querySelector('.container');
    if (loading) {
        container.classList.add('loading');
    } else {
        container.classList.remove('loading');
    }
}
