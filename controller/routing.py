"""Path computation. Pure Python: no Ryu or Mininet imports, so it is unit-testable.

Graph convention: nodes are switch ids (dpids). Every edge carries a ``ports``
dict mapping each endpoint to its own port facing the other one, e.g.
``g.add_edge(1, 2, ports={1: 2, 2: 3})``.
"""

import networkx as nx


def shortest_path(graph: nx.Graph, src, dst):
    """Return the shortest path from src to dst as a list of nodes.

    Returns None if either node is missing or no path exists.
    """
    try:
        return nx.shortest_path(graph, source=src, target=dst)
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None


def path_to_hops(graph: nx.Graph, path):
    """Turn a node path into (switch, out_port) hops.

    [1, 2, 3] -> [(1, port_on_1_to_2), (2, port_on_2_to_3), (3, None)]
    The last switch has no out_port here: its port toward the host is not
    stored in the graph. An empty path gives an empty list.
    """
    if not path:
        return []
    hops = []
    for src, dst in zip(path, path[1:]):  # noqa: RUF007 (pairwise needs py3.10, env is 3.9)
        hops.append((src, graph[src][dst]["ports"][src]))
    hops.append((path[-1], None))
    return hops
