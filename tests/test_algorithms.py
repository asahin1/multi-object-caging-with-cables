import pytest
import logging

import networkx as nx

from m_mocp.algorithms import (
    deadlock_exists,
    extract_active_subgraph,
    get_cable_subgraphs,
    identify_isolated_subroutes,
    compute_interlace_labels,
)

from m_mocp.object_caging_graph import ObjectCagingGraph

logger = logging.getLogger(__name__)


@pytest.fixture
def oc_graph_123():
    data = {
        "num_nodes": 3,
        "nodes": {
            "1": {
                "loop_no": [1],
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
    return ObjectCagingGraph.from_dict(data)


@pytest.fixture
def oc_graph_123456():
    data = {
        "num_nodes": 6,
        "nodes": {
            "1": {
                "x": 0.0,
                "y": 0.0,
                "neighbors": {
                    "2": 1,
                    "4": 2,
                },
            },
            "2": {
                "x": 12.0,
                "y": 0.0,
                "neighbors": {
                    "1": 1,
                    "3": 3,
                    "4": 4,
                    "5": 5,
                },
            },
            "3": {
                "x": 24.0,
                "y": 0.0,
                "neighbors": {
                    "2": 3,
                    "5": 6,
                },
            },
            "4": {
                "x": 6.0,
                "y": 8.0,
                "neighbors": {
                    "1": 2,
                    "2": 4,
                    "5": 7,
                    "6": 8,
                },
            },
            "5": {
                "x": 18.0,
                "y": 8.0,
                "neighbors": {
                    "2": 5,
                    "3": 6,
                    "4": 7,
                    "6": 9,
                },
            },
            "6": {
                "x": 12.0,
                "y": 16.0,
                "neighbors": {
                    "4": 8,
                    "5": 9,
                },
            },
        },
        "num_loops": 3,
        "loops": {"1": [1, 2, 4, 1], "2": [2, 3, 5, 2], "3": [4, 5, 6, 4]},
        "edges": {
            "1": {"x": [0.0, 12.0], "y": [0.0, 0.0]},
            "2": {"x": [0.0, 6.0], "y": [0.0, 8.0]},
            "3": {"x": [12.0, 24.0], "y": [0.0, 0.0]},
            "4": {"x": [12.0, 6.0], "y": [0.0, 8.0]},
            "5": {"x": [12.0, 18.0], "y": [0.0, 8.0]},
            "6": {"x": [24.0, 18.0], "y": [0.0, 8.0]},
            "7": {"x": [6.0, 18.0], "y": [8.0, 8.0]},
            "8": {"x": [6.0, 12.0], "y": [8.0, 16.0]},
            "9": {"x": [18.0, 12.0], "y": [8.0, 16.0]},
        },
    }
    return ObjectCagingGraph.from_dict(data)


@pytest.fixture
def cable_subgraphs_setup_with_isolated_subroutes(oc_graph_123456):
    milp_variable_vals = {
        "x1_1,2": 1.0,
        "x1_2,1": 0.0,
        "x1_2,3": 1.0,
        "x1_3,2": 0.0,
        "x1_1,4": 0.0,
        "x1_4,1": 0.0,
        "x1_2,4": 0.0,
        "x1_4,2": 0.0,
        "x1_2,5": 0.0,
        "x1_5,2": 0.0,
        "x1_3,5": 0.0,
        "x1_5,3": 0.0,
        "x1_4,6": 0.0,
        "x1_6,4": 1.0,
        "x1_4,5": 1.0,
        "x1_5,4": 0.0,
        "x1_5,6": 1.0,
        "x1_6,5": 0.0,
        "x2_1,2": 0.0,
        "x2_2,1": 0.0,
        "x2_2,3": 0.0,
        "x2_3,2": 0.0,
        "x2_1,4": 1.0,
        "x2_4,1": 0.0,
        "x2_2,4": 0.0,
        "x2_4,2": 1.0,
        "x2_2,5": 1.0,
        "x2_5,2": 0.0,
        "x2_3,5": 0.0,
        "x2_5,3": 1.0,
        "x2_4,6": 0.0,
        "x2_6,4": 0.0,
        "x2_4,5": 0.0,
        "x2_5,4": 0.0,
        "x2_5,6": 0.0,
        "x2_6,5": 0.0,
    }
    H = get_cable_subgraphs(2, oc_graph_123456, milp_variable_vals)
    return H, [1, 1]


@pytest.fixture
def cable_subgraphs_setup_without_isolated_subroutes(oc_graph_123):
    milp_variable_vals = {
        "x1_1,2": 1.0,
        "x1_2,1": 0.0,
        "x1_1,3": 0.0,
        "x1_3,1": 0.0,
        "x1_2,3": 1.0,
        "x1_3,2": 0.0,
        "x2_1,2": 0.0,
        "x2_2,1": 0.0,
        "x2_1,3": 1.0,
        "x2_3,1": 0.0,
        "x2_2,3": 0.0,
        "x2_3,2": 0.0,
    }
    H = get_cable_subgraphs(2, oc_graph_123, milp_variable_vals)
    return H, [1, 1]


def test_extract_active_subgraph_1_edge_from_3_cycle():
    G = nx.DiGraph()
    G.add_edge(1, 2, weight=1)
    G.add_edge(2, 1, weight=0)
    G.add_edge(2, 3, weight=1e-4)
    G.add_edge(3, 2, weight=1e-4)
    G.add_edge(1, 3, weight=1e-4)
    G.add_edge(3, 1, weight=1e-4)
    threshold = 0.5
    G_active = nx.DiGraph()
    G_active.add_edge(1, 2, weight=1)
    assert nx.utils.graphs_equal(extract_active_subgraph(G, threshold), G_active)


def test_extract_active_subgraph_trail():
    G = nx.DiGraph()
    G.add_edge(1, 2, weight=1)
    G.add_edge(2, 1, weight=0)
    G.add_edge(2, 3, weight=1)
    G.add_edge(3, 2, weight=0)
    threshold = 0.5
    G_active = nx.DiGraph()
    G_active.add_edge(1, 2, weight=1)
    G_active.add_edge(2, 3, weight=1)
    assert nx.utils.graphs_equal(extract_active_subgraph(G, threshold), G_active)


def test_get_cable_subgraph_missing_variable(oc_graph_123):
    milp_variable_vals = {}
    n_cables = 3
    with pytest.raises(KeyError):
        get_cable_subgraphs(n_cables, oc_graph_123, milp_variable_vals)


def test_get_cable_subgraph(oc_graph_123):
    milp_variable_vals = {
        "x1_1,2": 1.0,
        "x1_2,1": 0.0,
        "x1_1,3": 0.0,
        "x1_3,1": 0.0,
        "x1_2,3": 0.0,
        "x1_3,2": 0.0,
        "x2_1,2": 0.0,
        "x2_2,1": 0.0,
        "x2_1,3": 1.0,
        "x2_3,1": 0.0,
        "x2_2,3": 0.0,
        "x2_3,2": 1.0,
    }
    subgraph1 = nx.DiGraph()
    subgraph1.add_edge(1, 2, weight=1.0)
    subgraph2 = nx.DiGraph()
    subgraph2.add_edge(1, 3, weight=1.0)
    subgraph2.add_edge(3, 2, weight=1.0)
    n_cables = 2
    H = get_cable_subgraphs(n_cables, oc_graph_123, milp_variable_vals)
    assert len(H) == 2
    assert nx.utils.graphs_equal(H[0], subgraph1)
    assert nx.utils.graphs_equal(H[1], subgraph2)


def test_identify_isolated_subroutes_no_subroute(
    cable_subgraphs_setup_without_isolated_subroutes,
):
    H = cable_subgraphs_setup_without_isolated_subroutes[0]
    start_positions = cable_subgraphs_setup_without_isolated_subroutes[1]
    assert identify_isolated_subroutes(H, start_positions) == []


def test_identify_isolated_subroutes_yes_subroute(
    cable_subgraphs_setup_with_isolated_subroutes,
):
    H = cable_subgraphs_setup_with_isolated_subroutes[0]
    start_positions = cable_subgraphs_setup_with_isolated_subroutes[1]
    assert identify_isolated_subroutes(H, start_positions) == [[4, 5, 6]]


def test_compute_interlace_labels_simple(oc_graph_123):
    trails = [[1, 2, 3], [1, 3]]
    assert compute_interlace_labels(oc_graph_123, trails) == {
        1: True,
        2: False,
        3: True,
    }


def test_compute_interlace_labels_complex(oc_graph_123456):
    trails = [[1, 2, 5, 3], [1, 4, 5, 6], [6, 4, 2, 3]]
    assert compute_interlace_labels(oc_graph_123456, trails) == {
        1: True,
        2: True,
        3: True,
        4: True,
        5: False,
        6: True,
    }
    trails = [[1, 2, 5, 6], [1, 4, 5, 3], [6, 4, 2, 3]]
    assert compute_interlace_labels(oc_graph_123456, trails) == {
        1: True,
        2: True,
        3: True,
        4: True,
        5: True,
        6: True,
    }
    trails = [[1, 2, 5, 3], [1, 4, 5, 6], [6, 4, 2, 3]]
    assert compute_interlace_labels(oc_graph_123456, trails) == {
        1: True,
        2: True,
        3: True,
        4: True,
        5: False,
        6: True,
    }


def test_identify_deadlock():
    trails = [[1, 2, 6, 3, 4], [4, 7, 3, 2, 5, 1]]
    B = {1: True, 2: True, 3: True, 4: True, 5: False, 6: False, 7: False}
    assert deadlock_exists(trails, B) == True
    trails = [[3, 2], [3, 1, 5, 4], [4, 1, 2]]
    B = {1: True, 4: True, 5: False, 2: True, 3: True}
    assert deadlock_exists(trails, B) == False
    trails = [[1, 2, 5, 3], [1, 4, 5, 6], [6, 4, 2, 3]]
    B = {1: True, 2: True, 3: True, 4: True, 5: False, 6: True}
    assert deadlock_exists(trails, B) == False
    trails = [[1, 2, 5, 6], [1, 4, 5, 3], [6, 4, 2, 3]]
    B = {
        1: True,
        2: True,
        3: True,
        4: True,
        5: True,
        6: True,
    }
    assert deadlock_exists(trails, B) == False
    trails = [[1, 2, 5, 3], [1, 4, 5, 6], [6, 4, 2, 3]]
    B = {
        1: True,
        2: True,
        3: True,
        4: True,
        5: False,
        6: True,
    }
    assert deadlock_exists(trails, B) == False

    trails = [
        [17, 7, 11, 16, 13, 5, 4, 13, 15, 10, 6, 1, 2, 12, 18],
        [17, 11, 9, 5, 3, 1, 4, 6, 8, 2, 3, 9, 7, 14, 12, 8, 10, 18],
    ]
    B = {
        1: False,
        2: True,
        3: False,
        4: True,
        5: True,
        6: True,
        7: False,
        8: False,
        9: False,
        10: False,
        11: True,
        12: True,
        13: False,
        14: False,
        15: False,
        16: False,
        17: True,
        18: True,
    }
    assert deadlock_exists(trails, B) == False
