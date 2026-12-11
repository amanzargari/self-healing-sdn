import networkx as nx

from controller.routing import path_to_hops, shortest_path


def ring(n):
    """Ring of switches 1..n."""
    return nx.cycle_graph(range(1, n + 1))


def line_with_ports():
    g = nx.Graph()
    g.add_edge(1, 2, ports={1: 2, 2: 3})
    g.add_edge(2, 3, ports={2: 4, 3: 2})
    return g


def test_line():
    assert shortest_path(line_with_ports(), 1, 3) == [1, 2, 3]


def test_same_node():
    assert shortest_path(line_with_ports(), 2, 2) == [2]


def test_ring_direct_neighbour():
    assert shortest_path(ring(4), 1, 2) == [1, 2]


def test_ring_wraparound_link():
    assert shortest_path(ring(4), 4, 1) == [4, 1]


def test_tie_is_a_valid_shortest_path():
    g = ring(4)
    path = shortest_path(g, 1, 3)
    assert path[0] == 1
    assert path[-1] == 3
    assert len(path) == 3
    assert all(g.has_edge(a, b) for a, b in zip(path, path[1:]))  # noqa: RUF007


def test_no_path():
    g = nx.Graph()
    g.add_edge(1, 2)
    g.add_edge(3, 4)
    assert shortest_path(g, 1, 3) is None


def test_missing_node():
    g = nx.Graph()
    g.add_edge(1, 2)
    assert shortest_path(g, 1, 3) is None


def test_link_failure_takes_the_long_way():
    g = ring(4)
    g.remove_edge(1, 2)
    assert shortest_path(g, 1, 2) == [1, 4, 3, 2]


def test_hops_use_the_port_of_the_sending_switch():
    g = line_with_ports()
    assert path_to_hops(g, [1, 2, 3]) == [(1, 2), (2, 4), (3, None)]


def test_hops_differ_by_direction():
    g = line_with_ports()
    assert path_to_hops(g, [3, 2, 1]) == [(3, 2), (2, 3), (1, None)]


def test_hops_single_and_empty_path():
    g = line_with_ports()
    assert path_to_hops(g, [2]) == [(2, None)]
    assert path_to_hops(g, []) == []
