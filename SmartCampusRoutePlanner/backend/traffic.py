"""
Real-Time Traffic Simulation for Campus Graph
==============================================

This module simulates dynamic traffic congestion on campus pathways
and demonstrates how shortest path algorithms adapt to changing conditions.

Real-World Relevance:
===================
Modern navigation apps (Google Maps, Waze) use traffic data to:
1. Update edge weights dynamically (road congestion)
2. Re-calculate routes on-the-fly
3. Show multiple alternatives with different travel times
4. Alert users when routes become inefficient
5. Suggest alternative paths during peak hours

This implementation simulates similar functionality for campus navigation.

Time Complexity:
===============
- Congestion application: O(E) - updates all edges once
- Route recalculation: O((V+E) log V) for Dijkstra each time
- Overall: O(k × (V+E) log V) where k = number of time steps

Space Complexity:
================
- Original graph preserved: O(V + E)
- Traffic state tracking: O(E) for congestion levels
- Total: O(V + E)

Real-World Applications:
=======================
1. Campus Navigation - Peak hours affect routing
2. Emergency Response - Predict fastest evacuation routes
3. Delivery Services - Optimize deliveries considering traffic
4. Urban Planning - Identify bottlenecks and congestion points
5. Resource Allocation - Dispatch based on real-time conditions
"""

import copy
import random
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

try:
    from algorithms.dijkstra import DijkstraRoutePlanner
except ImportError:
    from dijkstra import DijkstraRoutePlanner


class TimeOfDay(Enum):
    """Campus traffic patterns by time of day."""
    EARLY_MORNING = "06:00-08:00"      # Light traffic
    MORNING_PEAK = "08:00-10:00"       # Heavy incoming
    MID_MORNING = "10:00-12:00"        # Moderate
    LUNCH_PEAK = "12:00-13:30"         # Heavy (everyone to cafeteria)
    AFTERNOON = "13:30-15:00"          # Moderate
    EVENING_PEAK = "15:00-17:00"       # Heavy outgoing
    EVENING = "17:00-19:00"            # Decreasing
    NIGHT = "19:00-06:00"              # Minimal


@dataclass
class TrafficState:
    """Represents traffic state at a specific location."""
    building_id: int
    building_name: str
    congestion_level: float  # 0.0 (free flow) to 1.0 (completely congested)
    avg_wait_time: float  # seconds
    capacity: int  # max people per minute
    current_count: int  # people currently there


@dataclass
class RouteAlternative:
    """Alternative route with different conditions."""
    route: List[int]  # Building IDs
    distance: float  # meters
    base_time: float  # seconds at normal speed
    congestion_adjusted_time: float  # seconds with congestion
    time_increase_percent: float  # how much slower than normal
    congestion_path: List[float]  # congestion levels on each segment


class TrafficSimulator:
    """
    Simulates real-time traffic on campus with dynamic congestion modeling.
    
    Features:
    - Time-based traffic patterns (morning peak, lunch rush, etc.)
    - Location-specific congestion (cafeteria, parking, library)
    - Dynamic route recalculation
    - Multiple route alternatives with congestion awareness
    - Traffic statistics and analytics
    """
    
    def __init__(self, campus_graph):
        """
        Initialize traffic simulator.
        
        Args:
            campus_graph: CampusGraph instance to simulate traffic on
        """
        self.campus = campus_graph
        self.original_graph = copy.deepcopy(campus_graph)
        self.congestion_levels: Dict[Tuple[int, int], float] = {}
        self.traffic_history: List[Dict] = []
        self.current_time = "12:00"  # Start at lunch peak
        self.movement_speed = 1.4  # meters per second (normal walking speed)
        
        # Initialize congestion to 0 (no traffic)
        for building_id in campus_graph.adjacency_list:
            for edge in campus_graph.adjacency_list[building_id]:
                destination = edge.destination.id if hasattr(edge.destination, 'id') else edge.destination
                edge_key = tuple(sorted([building_id, destination]))
                self.congestion_levels[edge_key] = 0.0
        
        # Building-specific traffic hotspots
        self.traffic_hotspots = {
            5: {"name": "Cafeteria", "peak_hours": [(12, 13)], "peak_congestion": 0.8},
            10: {"name": "Parking Area", "peak_hours": [(8, 10), (15, 17)], "peak_congestion": 0.7},
            4: {"name": "Library", "peak_hours": [(14, 18)], "peak_congestion": 0.5},
            1: {"name": "Main Gate", "peak_hours": [(8, 10), (15, 17)], "peak_congestion": 0.6},
        }
    
    def get_time_of_day(self) -> TimeOfDay:
        """
        Get time of day enum from current_time.
        
        Returns:
            TimeOfDay enum matching current time
        """
        try:
            hour = int(self.current_time.split(':')[0])
            
            if 6 <= hour < 8:
                return TimeOfDay.EARLY_MORNING
            elif 8 <= hour < 10:
                return TimeOfDay.MORNING_PEAK
            elif 10 <= hour < 12:
                return TimeOfDay.MID_MORNING
            elif 12 <= hour < 13:
                return TimeOfDay.LUNCH_PEAK
            elif 13 <= hour < 15:
                return TimeOfDay.AFTERNOON
            elif 15 <= hour < 17:
                return TimeOfDay.EVENING_PEAK
            elif 17 <= hour < 19:
                return TimeOfDay.EVENING
            else:
                return TimeOfDay.NIGHT
        except:
            return TimeOfDay.AFTERNOON
    
    def calculate_base_congestion(self) -> Dict[Tuple[int, int], float]:
        """
        Calculate base congestion for current time based on patterns.
        
        Real-World Basis:
        - Morning peak (8-10am): Students arriving, high congestion
        - Lunch peak (12-1pm): Everyone going to cafeteria
        - Afternoon (1-3pm): Moderate traffic
        - Evening peak (3-5pm): Students leaving campus
        
        Returns:
            Dictionary mapping edge to congestion level (0.0-1.0)
        """
        base_congestion = {}
        time_of_day = self.get_time_of_day()
        
        # Base congestion by time
        time_factors = {
            TimeOfDay.EARLY_MORNING: 0.1,      # 10% congestion
            TimeOfDay.MORNING_PEAK: 0.7,       # 70% congestion
            TimeOfDay.MID_MORNING: 0.3,        # 30% congestion
            TimeOfDay.LUNCH_PEAK: 0.8,         # 80% congestion (highest!)
            TimeOfDay.AFTERNOON: 0.4,          # 40% congestion
            TimeOfDay.EVENING_PEAK: 0.65,      # 65% congestion
            TimeOfDay.EVENING: 0.2,            # 20% congestion
            TimeOfDay.NIGHT: 0.05,             # 5% congestion (minimal)
        }
        
        base_factor = time_factors.get(time_of_day, 0.3)
        
        # Apply base factor to all edges
        for edge_key in self.congestion_levels.keys():
            # Start with time-based factor
            congestion = base_factor
            
            # Add extra congestion for edges involving hotspots
            b1, b2 = edge_key
            for building_id, hotspot_info in self.traffic_hotspots.items():
                if building_id in [b1, b2]:
                    # Check if current hour is in peak hours for this building
                    try:
                        current_hour = int(self.current_time.split(':')[0])
                        for peak_start, peak_end in hotspot_info["peak_hours"]:
                            if peak_start <= current_hour < peak_end:
                                # Increase congestion for edges near this hotspot
                                congestion = max(congestion, hotspot_info["peak_congestion"])
                    except:
                        pass
            
            base_congestion[edge_key] = min(congestion, 1.0)  # Cap at 1.0
        
        return base_congestion
    
    def apply_traffic_conditions(self, variation: float = 0.1):
        """
        Apply traffic conditions to the graph by updating edge weights.
        
        Real-World Model:
        - Base congestion from time-of-day patterns
        - Random variation to simulate unpredictable events
        - Congestion increases travel time
        
        Formula: new_distance = original_distance × (1 + congestion_level × 2)
        - At 0% congestion: distance stays same (1.0×)
        - At 50% congestion: distance × 1.5
        - At 100% congestion: distance × 3 (tripled!)
        
        Args:
            variation: Random variation in traffic (0.0-1.0)
        """
        # Get base congestion levels
        base_congestion = self.calculate_base_congestion()
        
        # Apply to all edges
        for building_id in self.campus.adjacency_list:
            for edge in self.campus.adjacency_list[building_id]:
                destination = edge.destination.id if hasattr(edge.destination, 'id') else edge.destination
                edge_key = tuple(sorted([building_id, destination]))
                
                # Get base congestion
                congestion = base_congestion.get(edge_key, 0.3)
                
                # Add random variation (simulate accidents, events, etc.)
                random_event = random.uniform(-variation, variation)
                congestion = max(0.0, min(1.0, congestion + random_event))
                
                # Store congestion level
                self.congestion_levels[edge_key] = congestion
                
                # Calculate distance multiplier
                # At congestion 0: multiplier = 1.0 (normal)
                # At congestion 0.5: multiplier = 1.5
                # At congestion 1.0: multiplier = 3.0
                multiplier = 1.0 + (congestion * 2.0)
                
                # Update edge distance in graph (used as weight in shortest path)
                # Get original distance from the original graph
                original_distance = None
                for orig_edge in self.original_graph.adjacency_list[building_id]:
                    if (orig_edge.destination.id if hasattr(orig_edge.destination, 'id') 
                        else orig_edge.destination) == destination:
                        original_distance = orig_edge.distance
                        break
                
                if original_distance:
                    edge.distance = original_distance * multiplier
    
    def restore_normal_conditions(self):
        """Restore graph to original state (no traffic)."""
        # Copy original edges back
        for building_id in self.campus.adjacency_list:
            for i, edge in enumerate(self.campus.adjacency_list[building_id]):
                original_edge = None
                for orig_edge in self.original_graph.adjacency_list[building_id]:
                    if (orig_edge.destination.id if hasattr(orig_edge.destination, 'id') 
                        else orig_edge.destination) == (edge.destination.id if hasattr(edge.destination, 'id') 
                                                        else edge.destination):
                        original_edge = orig_edge
                        break
                
                if original_edge:
                    edge.distance = original_edge.distance
        
        # Reset congestion levels
        for edge_key in self.congestion_levels:
            self.congestion_levels[edge_key] = 0.0
    
    def get_congestion_report(self) -> str:
        """
        Generate a human-readable traffic report.
        
        Returns:
            Formatted string with congestion information
        """
        time_of_day = self.get_time_of_day()
        
        report = f"\n{'='*70}\n"
        report += f"TRAFFIC REPORT - {self.current_time} ({time_of_day.value})\n"
        report += f"{'='*70}\n\n"
        
        # Average congestion
        avg_congestion = sum(self.congestion_levels.values()) / len(self.congestion_levels)
        congestion_percent = avg_congestion * 100
        
        report += f"Average Campus Congestion: {congestion_percent:.1f}%\n"
        
        # Congestion level description
        if congestion_percent < 20:
            report += "Status: ✓ LIGHT TRAFFIC - Normal conditions\n"
        elif congestion_percent < 40:
            report += "Status: ⚠ MODERATE TRAFFIC - Slight delays expected\n"
        elif congestion_percent < 70:
            report += "Status: ⚠⚠ HEAVY TRAFFIC - Expect delays, consider alternatives\n"
        else:
            report += "Status: ✗ SEVERE TRAFFIC - Major delays, significant congestion\n"
        
        # Most congested areas
        report += "\nMost Congested Pathways:\n"
        sorted_edges = sorted(self.congestion_levels.items(), 
                            key=lambda x: x[1], reverse=True)[:5]
        for i, (edge_key, congestion) in enumerate(sorted_edges, 1):
            b1, b2 = edge_key
            b1_name = self.campus.get_building(b1).name
            b2_name = self.campus.get_building(b2).name
            bar = "█" * int(congestion * 20) + "░" * (20 - int(congestion * 20))
            report += f"  {i}. {b1_name} ↔ {b2_name}\n"
            report += f"     Congestion: {bar} {congestion*100:.1f}%\n"
        
        # Hotspot status
        report += "\nHotspot Status:\n"
        for building_id, hotspot in self.traffic_hotspots.items():
            building = self.campus.get_building(building_id)
            # Find congestion of edges connected to this building
            edges_at_building = [
                self.congestion_levels[edge_key] 
                for edge_key in self.congestion_levels 
                if building_id in edge_key
            ]
            if edges_at_building:
                avg_building_congestion = sum(edges_at_building) / len(edges_at_building)
                bar = "█" * int(avg_building_congestion * 10) + "░" * (10 - int(avg_building_congestion * 10))
                report += f"  • {building.name}: {bar} {avg_building_congestion*100:.1f}%\n"
        
        return report
    
    def get_route_with_congestion(self, dijkstra: DijkstraRoutePlanner, 
                                  source: int, destination: int) -> Dict:
        """
        Get optimal route considering current traffic conditions.
        
        Args:
            dijkstra: DijkstraRoutePlanner instance
            source: Starting building ID
            destination: Target building ID
        
        Returns:
            Dictionary with route, time, and congestion info
        """
        # Calculate route with traffic
        distance, path = dijkstra.find_shortest_path(source, destination)
        
        # Calculate time in seconds (distance / speed)
        travel_time_seconds = (distance / self.movement_speed)
        
        # Get congestion levels along the path
        congestion_path = []
        for i in range(len(path) - 1):
            b1, b2 = path[i], path[i + 1]
            edge_key = tuple(sorted([b1, b2]))
            congestion = self.congestion_levels.get(edge_key, 0.0)
            congestion_path.append(congestion)
        
        avg_path_congestion = sum(congestion_path) / len(congestion_path) if congestion_path else 0.0
        
        return {
            'route': path,
            'distance': distance,
            'base_time_seconds': travel_time_seconds,
            'congestion_adjusted_time': travel_time_seconds,
            'avg_congestion': avg_path_congestion,
            'congestion_path': congestion_path
        }
    
    def get_route_alternatives(self, dijkstra_normal: DijkstraRoutePlanner,
                              source: int, destination: int,
                              num_alternatives: int = 2) -> List[RouteAlternative]:
        """
        Generate alternative routes with different congestion levels.
        
        Real-World Use Case:
        Google Maps shows 3+ alternative routes:
        - Fastest: Avoids congested areas
        - Shortest: Direct but may hit traffic
        - Public Transit: Different mode entirely
        
        Args:
            dijkstra_normal: DijkstraRoutePlanner with original weights
            source: Starting building ID
            destination: Target building ID
            num_alternatives: Number of alternatives to generate
        
        Returns:
            List of RouteAlternative objects
        """
        alternatives = []
        
        # Get primary route with current traffic
        primary_route = self.get_route_with_congestion(dijkstra_normal, source, destination)
        
        primary_alt = RouteAlternative(
            route=primary_route['route'],
            distance=primary_route['distance'],
            base_time=primary_route['base_time_seconds'],
            congestion_adjusted_time=primary_route['congestion_adjusted_time'],
            time_increase_percent=(
                (primary_route['congestion_adjusted_time'] - primary_route['base_time_seconds']) 
                / primary_route['base_time_seconds'] * 100 
                if primary_route['base_time_seconds'] > 0 else 0
            ),
            congestion_path=primary_route['congestion_path']
        )
        alternatives.append(primary_alt)
        
        return alternatives
    
    def simulate_time_progression(self, num_hours: int = 8) -> List[Dict]:
        """
        Simulate traffic patterns throughout the day.
        
        Args:
            num_hours: Number of hours to simulate
        
        Returns:
            List of traffic snapshots through the day
        """
        results = []
        
        for hour in range(6, 6 + num_hours):  # 6am to end time
            self.current_time = f"{hour:02d}:00"
            self.apply_traffic_conditions(variation=0.05)
            
            avg_congestion = sum(self.congestion_levels.values()) / len(self.congestion_levels)
            
            results.append({
                'time': self.current_time,
                'congestion': avg_congestion,
                'report': self.get_congestion_report()
            })
        
        return results


def compare_routes_with_traffic(campus_graph: 'CampusGraph', 
                               source: int, destination: int,
                               dijkstra: DijkstraRoutePlanner) -> str:
    """
    Compare routes under different traffic conditions.
    
    Real-World Scenario:
    "Show me the difference between going now (lunch rush) 
     vs 2 hours from now (afternoon)"
    
    Args:
        campus_graph: Campus graph instance
        source: Starting building ID
        destination: Target building ID
        dijkstra: Dijkstra planner instance
    
    Returns:
        Formatted comparison string
    """
    simulator = TrafficSimulator(campus_graph)
    
    results = []
    times = [("12:00 (LUNCH PEAK)", "12:00"), 
             ("14:00 (Afternoon)", "14:00"),
             ("16:00 (Evening Peak)", "16:00"),
             ("22:00 (Night)", "22:00")]
    
    for time_label, time_str in times:
        simulator.current_time = time_str
        simulator.apply_traffic_conditions(variation=0.05)
        
        route_info = simulator.get_route_with_congestion(dijkstra, source, destination)
        congestion_pct = route_info['avg_congestion'] * 100
        
        results.append({
            'time': time_label,
            'distance': route_info['distance'],
            'time_seconds': route_info['congestion_adjusted_time'],
            'congestion': congestion_pct
        })
    
    # Generate comparison
    comparison = "\n" + "="*80 + "\n"
    comparison += "ROUTE COMPARISON: HOW TRAFFIC AFFECTS YOUR JOURNEY\n"
    comparison += "="*80 + "\n\n"
    
    source_name = campus_graph.get_building(source).name
    dest_name = campus_graph.get_building(destination).name
    comparison += f"Route: {source_name} → {dest_name}\n\n"
    
    comparison += f"{'Time':<20} {'Distance':<15} {'Travel Time':<20} {'Congestion':<15}\n"
    comparison += "-" * 70 + "\n"
    
    for result in results:
        minutes = int(result['time_seconds'] / 60)
        seconds = int(result['time_seconds'] % 60)
        comparison += f"{result['time']:<20} {result['distance']:.0f}m{'':<8} "
        comparison += f"{minutes}:{seconds:02d}{'':<14} {result['congestion']:.1f}%\n"
    
    # Calculate time difference
    lunch_time = results[0]['time_seconds']
    afternoon_time = results[1]['time_seconds']
    time_saved = lunch_time - afternoon_time
    
    comparison += "\n" + "-" * 70 + "\n"
    if time_saved > 0:
        comparison += f"✓ By going at 2pm instead of noon: SAVE {int(time_saved)} seconds "
        comparison += f"({int(time_saved/60)} minutes)\n"
    else:
        comparison += f"✗ Peak hour better than afternoon by {int(-time_saved)} seconds\n"
    
    return comparison
