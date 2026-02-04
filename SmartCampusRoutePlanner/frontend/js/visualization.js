/**
 * Campus Graph Visualization
 * Beautiful animated graph showing all campus buildings and pathways
 */

class CampusGraphVisualizer {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        if (!this.canvas) return;
        
        this.ctx = this.canvas.getContext('2d');
        this.buildings = [];
        this.pathways = [];
        this.pathwayWeights = new Map(); // Store pathway weights
        this.blockedPathways = [];
        this.highlightedPath = [];
        this.animationFrame = 0;
        this.hoveredPathway = null;
        this.mousePos = { x: 0, y: 0 };
        
        // Set canvas size
        this.resizeCanvas();
        window.addEventListener('resize', () => this.resizeCanvas());
        
        // Mouse move for hover detection
        this.canvas.addEventListener('mousemove', (e) => this.handleMouseMove(e));
        
        // Initialize
        this.init();
        
        // Refresh blocked pathways periodically
        setInterval(() => this.fetchBlockedPathways(), 5000);
    }
    
    resizeCanvas() {
        const container = this.canvas.parentElement;
        this.canvas.width = container.offsetWidth;
        this.canvas.height = 600;
        this.width = this.canvas.width;
        this.height = this.canvas.height;
    }
    
    async init() {
        try {
            // Fetch buildings from API
            const buildingsResponse = await fetch('http://localhost:5000/api/buildings');
            const buildingsData = await buildingsResponse.json();
            
            // Fetch pathways with weights
            const pathwaysResponse = await fetch('http://localhost:5000/api/pathways');
            const pathwaysData = await pathwaysResponse.json();
            
            if (buildingsData.buildings && pathwaysData.pathways) {
                this.setupGraph(buildingsData.buildings);
                this.loadPathwayWeights(pathwaysData.pathways);
                await this.fetchBlockedPathways();
                this.animate();
            }
        } catch (error) {
            console.error('Error loading graph data:', error);
            this.drawPlaceholder();
        }
    }
    
    async fetchBlockedPathways() {
        try {
            const response = await fetch('http://localhost:5000/api/admin/blocked-pathways');
            const data = await response.json();
            
            // Extract blocked pathway IDs
            this.blockedPathways = [];
            if (data.blocked_pathways) {
                const pathways = Array.isArray(data.blocked_pathways) 
                    ? data.blocked_pathways 
                    : Object.values(data.blocked_pathways);
                
                pathways.forEach(pathway => {
                    this.blockedPathways.push({
                        from: Math.min(pathway.building1_id, pathway.building2_id),
                        to: Math.max(pathway.building1_id, pathway.building2_id)
                    });
                });
            }
        } catch (error) {
            console.error('Error fetching blocked pathways:', error);
            this.blockedPathways = [];
        }
    }
    
    isPathwayBlocked(from, to) {
        const minId = Math.min(from, to);
        const maxId = Math.max(from, to);
        return this.blockedPathways.some(p => p.from === minId && p.to === maxId);
    }
    
    loadPathwayWeights(pathwaysData) {
        // Store pathway weights in a map for quick lookup
        this.pathwayWeights.clear();
        pathwaysData.forEach(pathway => {
            const key = this.getPathwayKey(pathway.from, pathway.to);
            this.pathwayWeights.set(key, {
                distance: pathway.distance,
                weight: pathway.weight,
                congestion: pathway.congestion
            });
        });
        console.log('Loaded pathway weights:', this.pathwayWeights.size, 'pathways');
    }
    
    getPathwayKey(from, to) {
        const minId = Math.min(from, to);
        const maxId = Math.max(from, to);
        return `${minId}-${maxId}`;
    }
    
    handleMouseMove(e) {
        const rect = this.canvas.getBoundingClientRect();
        this.mousePos.x = e.clientX - rect.left;
        this.mousePos.y = e.clientY - rect.top;
        
        // Check if mouse is near any pathway
        this.hoveredPathway = null;
        for (const pathway of this.pathways) {
            const fromBuilding = this.buildings.find(b => b.id === pathway.from);
            const toBuilding = this.buildings.find(b => b.id === pathway.to);
            
            if (fromBuilding && toBuilding) {
                const dist = this.distanceToLine(
                    this.mousePos.x, this.mousePos.y,
                    fromBuilding.x, fromBuilding.y,
                    toBuilding.x, toBuilding.y
                );
                
                if (dist < 15) { // 15 pixel threshold (increased for easier detection)
                    this.hoveredPathway = pathway;
                    this.canvas.style.cursor = 'pointer';
                    console.log('Hovering over pathway:', pathway.from, '→', pathway.to, 'distance:', dist);
                    break;
                }
            }
        }
        
        if (!this.hoveredPathway) {
            this.canvas.style.cursor = 'default';
        }
    }
    
    distanceToLine(px, py, x1, y1, x2, y2) {
        // Calculate distance from point (px, py) to line segment (x1, y1)-(x2, y2)
        const A = px - x1;
        const B = py - y1;
        const C = x2 - x1;
        const D = y2 - y1;
        
        const dot = A * C + B * D;
        const lenSq = C * C + D * D;
        let param = -1;
        
        if (lenSq !== 0) param = dot / lenSq;
        
        let xx, yy;
        
        if (param < 0) {
            xx = x1;
            yy = y1;
        } else if (param > 1) {
            xx = x2;
            yy = y2;
        } else {
            xx = x1 + param * C;
            yy = y1 + param * D;
        }
        
        const dx = px - xx;
        const dy = py - yy;
        return Math.sqrt(dx * dx + dy * dy);
    }
    
    setupGraph(buildingsData) {
        // Calculate positions for circular layout
        const centerX = this.width / 2;
        const centerY = this.height / 2;
        const radius = Math.min(this.width, this.height) * 0.35;
        
        this.buildings = buildingsData.map((building, index) => {
            const angle = (index / buildingsData.length) * Math.PI * 2 - Math.PI / 2;
            return {
                id: building.id,
                name: building.name,
                type: building.type,
                x: centerX + Math.cos(angle) * radius,
                y: centerY + Math.sin(angle) * radius,
                radius: 25,
                color: this.getColorByType(building.type)
            };
        });
        
        // Define pathways (connections between buildings)
        this.pathways = [
            {from: 1, to: 2}, {from: 2, to: 3}, {from: 3, to: 4},
            {from: 4, to: 5}, {from: 5, to: 6}, {from: 1, to: 3},
            {from: 2, to: 4}, {from: 3, to: 6}, {from: 1, to: 10},
            {from: 10, to: 8}, {from: 8, to: 6}, {from: 3, to: 9},
            {from: 5, to: 7}, {from: 6, to: 7}
        ];
    }
    
    getColorByType(type) {
        const colors = {
            'junction': '#667eea',
            'administrative': '#f093fb',
            'classroom': '#4facfe',
            'facility': '#43e97b',
            'residential': '#feca57'
        };
        return colors[type] || '#667eea';
    }
    
    animate() {
        this.animationFrame++;
        this.draw();
        requestAnimationFrame(() => this.animate());
    }
    
    draw() {
        // Clear canvas
        this.ctx.clearRect(0, 0, this.width, this.height);
        
        // Draw pathways
        this.drawPathways();
        
        // Draw buildings
        this.drawBuildings();
        
        // Draw hover tooltip
        if (this.hoveredPathway) {
            this.drawTooltip();
        }
        
        // Draw legend
        this.drawLegend();
    }
    
    drawPathways() {
        this.pathways.forEach(pathway => {
            const fromBuilding = this.buildings.find(b => b.id === pathway.from);
            const toBuilding = this.buildings.find(b => b.id === pathway.to);
            
            if (!fromBuilding || !toBuilding) return;
            
            const isBlocked = this.isPathwayBlocked(pathway.from, pathway.to);
            const isHovered = this.hoveredPathway && 
                             this.hoveredPathway.from === pathway.from && 
                             this.hoveredPathway.to === pathway.to;
            
            // Animated pathway
            const pulse = Math.sin(this.animationFrame * 0.05) * 0.3 + 0.7;
            
            this.ctx.beginPath();
            this.ctx.moveTo(fromBuilding.x, fromBuilding.y);
            this.ctx.lineTo(toBuilding.x, toBuilding.y);
            
            if (isBlocked) {
                // Blocked pathway: red dotted line
                this.ctx.setLineDash([8, 8]);
                this.ctx.strokeStyle = `rgba(255, 107, 107, ${pulse * 0.6})`;
                this.ctx.lineWidth = isHovered ? 5 : 3;
            } else {
                // Normal pathway: blue solid line
                this.ctx.setLineDash([]);
                this.ctx.strokeStyle = `rgba(102, 126, 234, ${isHovered ? 0.8 : pulse * 0.3})`;
                this.ctx.lineWidth = isHovered ? 4 : 2;
            }
            
            this.ctx.stroke();
            this.ctx.setLineDash([]); // Reset dash pattern
        });
    }
    
    drawTooltip() {
        if (!this.hoveredPathway) return;
        
        const key = this.getPathwayKey(this.hoveredPathway.from, this.hoveredPathway.to);
        const weightData = this.pathwayWeights.get(key);
        
        console.log('Drawing tooltip for pathway:', this.hoveredPathway, 'key:', key, 'weightData:', weightData);
        
        if (!weightData) {
            console.log('No weight data found for key:', key);
            return;
        }
        
        const fromBuilding = this.buildings.find(b => b.id === this.hoveredPathway.from);
        const toBuilding = this.buildings.find(b => b.id === this.hoveredPathway.to);
        
        if (!fromBuilding || !toBuilding) return;
        
        // Tooltip content
        const lines = [
            `${fromBuilding.name} ↔ ${toBuilding.name}`,
            `Distance: ${weightData.distance}m`,
            `Congestion: ${weightData.congestion}%`,
            `Effective Weight: ${weightData.weight.toFixed(1)}m`
        ];
        
        // Calculate tooltip dimensions
        this.ctx.font = 'bold 14px Inter, sans-serif';
        const maxWidth = Math.max(...lines.map(line => this.ctx.measureText(line).width));
        const padding = 12;
        const lineHeight = 20;
        const tooltipWidth = maxWidth + padding * 2;
        const tooltipHeight = lines.length * lineHeight + padding * 2;
        
        // Position tooltip near mouse
        let x = this.mousePos.x + 15;
        let y = this.mousePos.y - 10;
        
        // Keep tooltip within canvas bounds
        if (x + tooltipWidth > this.width) x = this.mousePos.x - tooltipWidth - 15;
        if (y + tooltipHeight > this.height) y = this.height - tooltipHeight - 10;
        if (y < 0) y = 10;
        
        // Draw tooltip background with shadow
        this.ctx.shadowColor = 'rgba(0, 0, 0, 0.3)';
        this.ctx.shadowBlur = 10;
        this.ctx.shadowOffsetX = 2;
        this.ctx.shadowOffsetY = 2;
        
        this.ctx.fillStyle = 'rgba(255, 255, 255, 0.98)';
        this.ctx.beginPath();
        
        // Draw rounded rectangle (compatible way)
        const radius = 8;
        this.ctx.moveTo(x + radius, y);
        this.ctx.lineTo(x + tooltipWidth - radius, y);
        this.ctx.quadraticCurveTo(x + tooltipWidth, y, x + tooltipWidth, y + radius);
        this.ctx.lineTo(x + tooltipWidth, y + tooltipHeight - radius);
        this.ctx.quadraticCurveTo(x + tooltipWidth, y + tooltipHeight, x + tooltipWidth - radius, y + tooltipHeight);
        this.ctx.lineTo(x + radius, y + tooltipHeight);
        this.ctx.quadraticCurveTo(x, y + tooltipHeight, x, y + tooltipHeight - radius);
        this.ctx.lineTo(x, y + radius);
        this.ctx.quadraticCurveTo(x, y, x + radius, y);
        this.ctx.closePath();
        
        this.ctx.fill();
        
        // Reset shadow
        this.ctx.shadowColor = 'transparent';
        this.ctx.shadowBlur = 0;
        this.ctx.shadowOffsetX = 0;
        this.ctx.shadowOffsetY = 0;
        
        // Draw tooltip border
        this.ctx.strokeStyle = '#667eea';
        this.ctx.lineWidth = 2;
        this.ctx.stroke();
        
        // Draw text
        this.ctx.fillStyle = '#2d3748';
        this.ctx.font = 'bold 14px Inter, sans-serif';
        
        lines.forEach((line, index) => {
            if (index === 0) {
                this.ctx.fillStyle = '#667eea';
                this.ctx.font = 'bold 15px Inter, sans-serif';
            } else {
                this.ctx.fillStyle = '#4a5568';
                this.ctx.font = '13px Inter, sans-serif';
            }
            this.ctx.fillText(line, x + padding, y + padding + (index + 1) * lineHeight - 5);
        });
    }
    
    drawBuildings() {
        this.buildings.forEach((building, index) => {
            const pulse = Math.sin((this.animationFrame + index * 10) * 0.03) * 3 + building.radius;
            
            // Shadow
            this.ctx.beginPath();
            this.ctx.arc(building.x + 2, building.y + 2, pulse, 0, Math.PI * 2);
            this.ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
            this.ctx.fill();
            
            // Building node with gradient
            const gradient = this.ctx.createRadialGradient(
                building.x, building.y, 0,
                building.x, building.y, pulse
            );
            gradient.addColorStop(0, building.color);
            gradient.addColorStop(1, this.darkenColor(building.color, 20));
            
            this.ctx.beginPath();
            this.ctx.arc(building.x, building.y, pulse, 0, Math.PI * 2);
            this.ctx.fillStyle = gradient;
            this.ctx.fill();
            
            // Border
            this.ctx.strokeStyle = 'white';
            this.ctx.lineWidth = 3;
            this.ctx.stroke();
            
            // Building ID
            this.ctx.fillStyle = 'white';
            this.ctx.font = 'bold 14px Inter, sans-serif';
            this.ctx.textAlign = 'center';
            this.ctx.textBaseline = 'middle';
            this.ctx.fillText(building.id, building.x, building.y);
            
            // Building name
            this.ctx.fillStyle = '#2d3748';
            this.ctx.font = '600 12px Inter, sans-serif';
            this.ctx.textAlign = 'center';
            this.ctx.textBaseline = 'top';
            
            // Wrap text if needed
            const maxWidth = 120;
            const words = building.name.split(' ');
            let line = '';
            let y = building.y + pulse + 10;
            
            for (let word of words) {
                const testLine = line + word + ' ';
                const metrics = this.ctx.measureText(testLine);
                
                if (metrics.width > maxWidth && line !== '') {
                    this.ctx.fillText(line.trim(), building.x, y);
                    line = word + ' ';
                    y += 16;
                } else {
                    line = testLine;
                }
            }
            this.ctx.fillText(line.trim(), building.x, y);
        });
    }
    
    drawLegend() {
        const legendX = 20;
        const legendY = 20;
        const types = [
            {name: 'Junction', color: '#667eea'},
            {name: 'Administrative', color: '#f093fb'},
            {name: 'Classroom', color: '#4facfe'},
            {name: 'Facility', color: '#43e97b'},
            {name: 'Residential', color: '#feca57'}
        ];
        
        // Legend background
        this.ctx.fillStyle = 'rgba(255, 255, 255, 0.95)';
        this.ctx.shadowColor = 'rgba(0, 0, 0, 0.1)';
        this.ctx.shadowBlur = 10;
        this.ctx.shadowOffsetX = 0;
        this.ctx.shadowOffsetY = 2;
        this.ctx.fillRect(legendX, legendY, 180, types.length * 30 + 40);
        this.ctx.shadowBlur = 0;
        
        // Legend title
        this.ctx.fillStyle = '#2d3748';
        this.ctx.font = 'bold 14px Inter, sans-serif';
        this.ctx.textAlign = 'left';
        this.ctx.fillText('Building Types', legendX + 15, legendY + 25);
        
        // Legend items
        types.forEach((type, index) => {
            const y = legendY + 50 + index * 30;
            
            // Color circle
            this.ctx.beginPath();
            this.ctx.arc(legendX + 25, y, 8, 0, Math.PI * 2);
            this.ctx.fillStyle = type.color;
            this.ctx.fill();
            this.ctx.strokeStyle = 'white';
            this.ctx.lineWidth = 2;
            this.ctx.stroke();
            
            // Type name
            this.ctx.fillStyle = '#2d3748';
            this.ctx.font = '500 12px Inter, sans-serif';
            this.ctx.fillText(type.name, legendX + 45, y + 4);
        });
    }
    
    darkenColor(hex, percent) {
        const num = parseInt(hex.replace('#', ''), 16);
        const amt = Math.round(2.55 * percent);
        const R = Math.max((num >> 16) - amt, 0);
        const G = Math.max(((num >> 8) & 0x00FF) - amt, 0);
        const B = Math.max((num & 0x0000FF) - amt, 0);
        return `#${(0x1000000 + R * 0x10000 + G * 0x100 + B).toString(16).slice(1)}`;
    }
    
    drawPlaceholder() {
        this.ctx.fillStyle = '#f3f4f6';
        this.ctx.fillRect(0, 0, this.width, this.height);
        
        this.ctx.fillStyle = '#9ca3af';
        this.ctx.font = '18px Inter, sans-serif';
        this.ctx.textAlign = 'center';
        this.ctx.textBaseline = 'middle';
        this.ctx.fillText('Loading campus graph...', this.width / 2, this.height / 2);
    }
}

// Initialize visualization when DOM is loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        new CampusGraphVisualizer('graph-canvas');
    });
} else {
    new CampusGraphVisualizer('graph-canvas');
}
