"""
Unit tests for Dijkstra's algorithm

Test cases:
- Simple path finding
- Unreachable vertices
- Single vertex
- Congestion updates
"""

import pytest
from backend.algorithms.graph import CampusGraph
from backend.algorithms.dijkstra import DijkstraRoutePlanner


@pytest.fixture
def sample_graph():
    """Create a sample campus graph for testing"""
    graph = CampusGraph()
    
    # Add buildings
    buildings = [
        (1, "CSE Block", 0, 0),
        (2, "Library", 100, 100),
        (3, "Cafeteria", 200, 100),
        (4, "ECE Block", 150, 200),
    ]
    
    for bid, name, x, y in buildings:
        graph.add_building(bid, name, x, y)
    
    # Add pathways
    graph.add_pathway(1, 2, 100)  # CSE to Library: 100m
    graph.add_pathway(2, 3, 150)  # Library to Cafeteria: 150m
    graph.add_pathway(2, 4, 120)  # Library to ECE: 120m
    
    return graph


class TestDijkstra:
    """Test suite for Dijkstra's algorithm"""
    
    def test_simple_path(self, sample_graph):
        """Test finding a simple path"""
        planner = DijkstraRoutePlanner(sample_graph)
        distance, path = planner.find_shortest_path(1, 2)
        
        assert distance == 100
        assert path == [1, 2]
    
    def test_multi_hop_path(self, sample_graph):
        """Test finding a path with multiple hops"""
        planner = DijkstraRoutePlanner(sample_graph)
        distance, path = planner.find_shortest_path(1, 3)
        
        assert distance == 250  # 100 + 150
        assert path == [1, 2, 3]
    
    def test_unreachable_vertex(self, sample_graph):
        """Test when destination is unreachable"""
        planner = DijkstraRoutePlanner(sample_graph)
        distance, path = planner.find_shortest_path(1, 999)  # Non-existent vertex
        
        assert distance == float('inf')
        assert path == []
    
    def test_congestion_update(self, sample_graph):
        """Test algorithm with congestion"""
        planner = DijkstraRoutePlanner(sample_graph)
        
        # Update congestion on Library-Cafeteria path
        sample_graph.update_congestion(2, 3, 50)  # 50% congestion
        
        distance, path = planner.find_shortest_path(1, 3)
        
        # Distance should increase due to congestion
        assert distance > 250


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
