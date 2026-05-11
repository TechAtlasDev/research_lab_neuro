import pytest
from lab1.engine import GraphEngine

class MockGraph:
    def __init__(self):
        self.graph = {"A": [0, 0], "B": [10, 10]}
        self.edges = [("A", "B", 1.0)]

def test_engine_initialization():
    """Test if the engine initializes correctly without crashing."""
    # We use a try-except because some environments might not have a display
    try:
        engine = GraphEngine(width=800, height=600)
        assert engine.width == 800
        assert engine.height == 600
        assert engine.running is True
    except Exception as e:
        # If it fails due to NO DISPLAY, we skip the test instead of failing
        if "No available video device" in str(e) or "cannot open display" in str(e):
            pytest.skip("No video device available for Pygame initialization")
        else:
            raise e

def test_coordinate_scaling():
    """Test the scaling logic to ensure nodes are kept within bounds."""
    # Mock engine without initializing pygame display to avoid CI issues
    class StatelessEngine(GraphEngine):
        def __init__(self, w, h):
            self.width = w
            self.height = h
            self.offset_x = 0
            self.offset_y = 0
            self.zoom = 1.0
            self.selected_node = None

    engine = StatelessEngine(1000, 1000)
    
    # Range from 0 to 10
    min_coords = (0, 0)
    max_coords = (10, 10)
    
    # Point at (0,0) should be at center (width/2, height/2)
    # With zoom=1, offset=0: x = 0*50*1 + 1000/2 + 0 = 500
    pos_center = engine._to_screen((0, 0))
    assert pos_center == (500, 500)
    
    # Point at (2,2) should be at (500 + 2*50*1, 500 + 2*50*1) = (600, 600)
    pos_offset = engine._to_screen((2, 2))
    assert pos_offset == (600, 600)

def test_empty_graph_handling(capsys):
    """Test that the engine handles empty graphs gracefully."""
    class StatelessEngine(GraphEngine):
        def __init__(self):
            self.running = False
    
    engine = StatelessEngine()
    class EmptyGraph:
        def __init__(self):
            self.graph = {}
    
    engine.render(EmptyGraph())
    captured = capsys.readouterr()
    assert "Engine: Graph is empty." in captured.out
