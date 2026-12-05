import pytest
from unittest.mock import patch, mock_open
import json

from m_mocp.object_caging_graph import ObjectCagingGraph
from m_mocp.point_2d import Point2D


def test_from_dict():
    data = {
        "num_nodes": 3,
        "nodes": {
            "1": {
                "loop_no": [1, 2],
                "x": 267.0,
                "y": 251.0,
                "neighbors": {
                    "3": 2,
                    "2": 3,
                },
            },
            "2": {
                "loop_no": [1],
                "x": 0.0,
                "y": 313.0,
                "neighbors": {"3": 1, "1": 3},
            },
            "3": {
                "loop_no": [1],
                "x": 181.0,
                "y": 0.0,
                "neighbors": {"2": 1, "1": 2},
                "e1": [230, -86],
                "e2": [148, -94],
            },
        },
        "num_loops": 1,
        "loops": {"1": [1, 2, 3, 1]},
        "edges": {
            "1": {"x": [0.0, 77.0, 181.0], "y": [313.0, 159.0, 0.0]},
            "2": {"x": [181.0, 267.0], "y": [0.0, 251.0]},
            "3": {"x": [267.0, 0.0], "y": [251.0, 313.0], "cost": 274.10399486326355},
        },
    }
    graph = ObjectCagingGraph.from_dict(data)
    # Nodes
    assert all(node in graph.nodes for node in [1, 2, 3])
    # Edges
    assert (1, 2) in graph.edges
    assert (1, 3) in graph.edges
    assert (2, 3) in graph.edges
    # Degree
    assert graph.degree(1) == 2
    with pytest.raises(ValueError):
        graph.degree(0)
    # Neighbors
    assert all(node in graph.neighbors(2) for node in [1, 3])
    # Coords
    assert graph.coords(3) == Point2D(181, 0)
    # Cost
    assert graph.cost(2, 3) == pytest.approx(362.1693)
    assert graph.cost(1, 2) == pytest.approx(274.1039)
    assert graph.cost(1, 3) == pytest.approx(265.3243)
    # Object cycles
    assert graph.object_cycles == [[1, 2, 3, 1]]


def test_from_file():
    mock_data = '{"graph_scene1": {"imageName": "scene1.png", "num_nodes": 5, "nodes": {"1": {"loop_no": [1, 2], "x": 267.0, "y": 251.0, "neighbors": {"5": 2, "4": 3, "3": 4, "2": 5}}, "2": {"loop_no": [2], "x": 499.0, "y": 196.0, "neighbors": {"1": 5, "3": 6}, "e1": [596, 172], "e2": [546, 108]}, "3": {"loop_no": [2], "x": 334.0, "y": 499.0, "neighbors": {"1": 4, "2": 6}, "e1": [360, 595], "e2": [286, 586]}, "4": {"loop_no": [1], "x": 0.0, "y": 313.0, "neighbors": {"5": 1, "1": 3}, "e1": [-49, 399], "e2": [-97, 335]}, "5": {"loop_no": [1], "x": 181.0, "y": 0.0, "neighbors": {"4": 1, "1": 2}, "e1": [230, -86], "e2": [148, -94]}}, "num_loops": 2, "loops": {"1": [5, 1, 4, 5], "2": [1, 2, 3, 1]}, "edges": {"1": {"x": [0.0, 77.0, 181.0], "y": [313.0, 159.0, 0.0], "cost": 362.1693393666168}, "2": {"x": [181.0, 267.0], "y": [0.0, 251.0], "cost": 265.32432983049256}, "3": {"x": [267.0, 0.0], "y": [251.0, 313.0], "cost": 274.10399486326355}, "4": {"x": [334.0, 267.0], "y": [499.0, 251.0], "cost": 256.8910274805253}, "5": {"x": [267.0, 499.0], "y": [251.0, 196.0], "cost": 238.4302833114955}, "6": {"x": [499.0, 334.0], "y": [196.0, 499.0], "cost": 345.0130432317016}}}, "graph_scene2": {"imageName": "scene2.png", "num_nodes": 5, "nodes": {"1": {"loop_no": [1, 2], "x": 257.0, "y": 248.0, "neighbors": {"3": 1, "2": 2, "5": 5, "4": 6}}, "2": {"loop_no": [1], "x": 499.0, "y": 143.0, "neighbors": {"1": 2, "3": 3}, "e1": [590, 103], "e2": [513, 44]}, "3": {"loop_no": [1], "x": 445.0, "y": 499.0, "neighbors": {"1": 1, "2": 3}, "e1": [504, 578], "e2": [430, 597]}, "4": {"loop_no": [2], "x": 0.0, "y": 359.0, "neighbors": {"5": 4, "1": 6}, "e1": [-17, 457], "e2": [-91, 398]}, "5": {"loop_no": [2], "x": 63.0, "y": 0.0, "neighbors": {"4": 4, "1": 5}, "e1": [80, -98], "e2": [1, -78]}}, "num_loops": 2, "loops": {"1": [1, 2, 3, 1], "2": [5, 1, 4, 5]}, "edges": {"1": {"x": [445.0, 257.0], "y": [499.0, 248.0], "cost": 313.6000637755037}, "2": {"x": [257.0, 350.0, 499.0], "y": [248.0, 137.0, 143.0], "cost": 293.9309770696157}, "3": {"x": [499.0, 445.0], "y": [143.0, 499.0], "cost": 360.0722149791622}, "4": {"x": [0.0, 63.0], "y": [359.0, 0.0], "cost": 364.4859393721519}, "5": {"x": [63.0, 257.0], "y": [0.0, 248.0], "cost": 314.8650504581288}, "6": {"x": [257.0, 193.0, 93.0, 0.0], "y": [248.0, 344.0, 369.0, 359.0], "cost": 311.99137074707005}}}, "graph_scene3": {"imageName": "scene3.png", "num_nodes": 5, "nodes": {"1": {"loop_no": [1, 2], "x": 260.0, "y": 192.0, "neighbors": {"3": 1, "2": 3, "4": 4, "5": 5}}, "2": {"loop_no": [1], "x": 344.0, "y": 0.0, "neighbors": {"3": 2, "1": 3}, "e1": [443, -10], "e2": [384, -91]}, "3": {"loop_no": [1], "x": 0.0, "y": 35.0, "neighbors": {"1": 1, "2": 2}, "e1": [-85, -16], "e2": [-99, 45]}, "4": {"loop_no": [2], "x": 134.0, "y": 499.0, "neighbors": {"1": 4, "5": 6}, "e1": [96, 591], "e2": [37, 524]}, "5": {"loop_no": [2], "x": 499.0, "y": 402.0, "neighbors": {"1": 5, "4": 6}, "e1": [573, 467], "e2": [595, 376]}}, "num_loops": 2, "loops": {"1": [3, 2, 1, 3], "2": [1, 5, 4, 1]}, "edges": {"1": {"x": [260.0, 0.0], "y": [192.0, 35.0], "cost": 303.7252047492931}, "2": {"x": [0.0, 344.0], "y": [35.0, 0.0], "cost": 345.77593901253454}, "3": {"x": [344.0, 344.0, 260.0], "y": [0.0, 212.0, 192.0], "cost": 298.3481325796916}, "4": {"x": [134.0, 165.0, 260.0], "y": [499.0, 262.0, 192.0], "cost": 357.02306492234675}, "5": {"x": [260.0, 499.0], "y": [192.0, 402.0], "cost": 318.15247916682966}, "6": {"x": [499.0, 134.0], "y": [402.0, 499.0], "cost": 377.6691673938978}}}, "graph_scene4": {"imageName": "scene4.png", "num_nodes": 5, "nodes": {"1": {"loop_no": [1, 2], "x": 243.0, "y": 286.0, "neighbors": {"2": 2, "3": 3, "4": 4, "5": 5}}, "2": {"loop_no": [1], "x": 350.0, "y": 0.0, "neighbors": {"3": 1, "1": 2}, "e1": [440, -41], "e2": [384, -93]}, "3": {"loop_no": [1], "x": 0.0, "y": 159.0, "neighbors": {"2": 1, "1": 3}, "e1": [-90, 200], "e2": [-88, 112]}, "4": {"loop_no": [2], "x": 182.0, "y": 499.0, "neighbors": {"1": 4, "5": 6}, "e1": [154, 594], "e2": [85, 523]}, "5": {"loop_no": [2], "x": 499.0, "y": 420.0, "neighbors": {"1": 5, "4": 6}, "e1": [587, 466], "e2": [595, 395]}}, "num_loops": 2, "loops": {"1": [2, 1, 3, 2], "2": [1, 5, 4, 1]}, "edges": {"1": {"x": [0.0, 350.0], "y": [159.0, 0.0], "cost": 384.422944164367}, "2": {"x": [350.0, 350.0, 243.0], "y": [0.0, 235.0, 286.0], "cost": 353.53269591129697}, "3": {"x": [243.0, 173.0, 0.0], "y": [286.0, 261.0, 159.0], "cost": 275.1611182707759}, "4": {"x": [182.0, 163.0, 243.0], "y": [499.0, 406.0, 286.0], "cost": 239.14307081923386}, "5": {"x": [243.0, 300.0, 499.0], "y": [286.0, 309.0, 420.0], "cost": 289.329431965566}, "6": {"x": [499.0, 182.0], "y": [420.0, 499.0], "cost": 326.6955769519998}}}, "graph_scene5": {"imageName": "scene5.png", "num_nodes": 5, "nodes": {"1": {"loop_no": [1, 2], "x": 234.0, "y": 246.0, "neighbors": {"3": 1, "2": 2, "5": 5, "4": 6}}, "2": {"loop_no": [1], "x": 499.0, "y": 155.0, "neighbors": {"1": 2, "3": 3}, "e1": [593, 122], "e2": [532, 61]}, "3": {"loop_no": [1], "x": 375.0, "y": 499.0, "neighbors": {"1": 1, "2": 3}, "e1": [423, 586], "e2": [341, 592]}, "4": {"loop_no": [2], "x": 0.0, "y": 333.0, "neighbors": {"5": 4, "1": 6}, "e1": [-27, 428], "e2": [-93, 367]}, "5": {"loop_no": [2], "x": 97.0, "y": 0.0, "neighbors": {"4": 4, "1": 5}, "e1": [124, -95], "e2": [48, -87]}}, "num_loops": 2, "loops": {"1": [1, 2, 3, 1], "2": [5, 1, 4, 5]}, "edges": {"1": {"x": [375.0, 234.0], "y": [499.0, 246.0], "cost": 289.6377047278203}, "2": {"x": [234.0, 350.0, 499.0], "y": [246.0, 199.0, 155.0], "cost": 280.52076796529457}, "3": {"x": [499.0, 375.0], "y": [155.0, 499.0], "cost": 365.6665147371304}, "4": {"x": [0.0, 97.0], "y": [333.0, 0.0], "cost": 346.8400207588507}, "5": {"x": [97.0, 234.0], "y": [0.0, 246.0], "cost": 281.5759222660915}, "6": {"x": [234.0, 160.0, 0.0], "y": [246.0, 280.0, 333.0], "cost": 249.98678822165914}}}}'
    with patch("builtins.open", mock_open(read_data=mock_data)):
        with patch("json.load", return_value=json.loads(mock_data)):
            graph = ObjectCagingGraph.from_file("fake_path.json", "graph_scene1")
            # Nodes
            assert all(node in graph.nodes for node in [1, 2, 3, 4, 5])
            # Edges
            assert (1, 2) in graph.edges
            assert (1, 3) in graph.edges
            assert (2, 3) in graph.edges
            # Degree
            assert graph.degree(1) == 4
            with pytest.raises(ValueError):
                graph.degree(0)
            # Neighbors
            assert all(node in graph.neighbors(2) for node in [1, 3])
            # Coords
            assert graph.coords(5) == Point2D(181, 0)
            # Cost
            assert graph.cost(4, 5) == pytest.approx(362.1693)
            assert graph.cost(1, 4) == pytest.approx(274.1039)
            assert graph.cost(1, 5) == pytest.approx(265.3243)
            # Object cycles
            assert [1, 2, 3, 1] in graph.object_cycles
