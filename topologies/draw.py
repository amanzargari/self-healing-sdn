import sys
import networkx as nx
import matplotlib.pyplot as plt

sys.path.append("/usr/lib/python3/dist-packages")  # where apt installed mininet
from ring import RingTopo
from mesh import MeshTopo


def draw(topo, out):
    g = nx.Graph(topo.links())
    switches = [n for n in g if n.startswith("s")]
    hosts = [n for n in g if n.startswith("h")]
    pos = nx.shell_layout(g, nlist=[switches, hosts])
    nx.draw_networkx_edges(g, pos)
    nx.draw_networkx_nodes(g, pos, nodelist=switches, node_color="tab:blue", node_shape="s")
    nx.draw_networkx_nodes(g, pos, nodelist=hosts, node_color="tab:green", node_size=300)
    nx.draw_networkx_labels(g, pos, font_color="white")
    plt.axis("off")
    plt.savefig(out, dpi=1000, bbox_inches="tight")
    plt.close()

if __name__ == "__main__":
    if sys.argv[1] == "ring":
        draw(RingTopo(n=int(sys.argv[2]) if len(sys.argv) > 2 else 4), "docs/ring.png")
    elif sys.argv[1] == "mesh":
        draw(MeshTopo(n=int(sys.argv[2]) if len(sys.argv) > 2 else 6), "docs/mesh.png")