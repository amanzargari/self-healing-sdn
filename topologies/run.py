import argparse
from functools import partial

from mininet.cli import CLI
from mininet.link import TCLink
from mininet.log import setLogLevel
from mininet.net import Mininet
from mininet.node import OVSSwitch, RemoteController

from mesh import MeshTopo
from ring import RingTopo


TOPOS = {"ring": RingTopo, "mesh": MeshTopo}

def parse_args():
    parser = argparse.ArgumentParser(description="Run a Mininet topology")

    parser.add_argument("--topo", choices=TOPOS, default="ring", help="Topology to run")
    parser.add_argument("--switches", type=int, default=4, help="Number of switches in the topology")
    parser.add_argument("--controller-ip", default="127.0.0.1", help="IP address of the remote controller")
    parser.add_argument("--controller-port", type=int, default=6653, help="Port of the remote controller")

    return parser.parse_args()


def main():
    args = parse_args()

    net = Mininet(
        topo=TOPOS[args.topo](n=args.switches),
        switch=partial(OVSSwitch, protocols="OpenFlow13"),
        link=TCLink,
        controller=None,
        build=False,
    )

    net.addController("c0", controller=RemoteController, ip=args.controller_ip, port=args.controller_port)

    net.build()
    net.start()

    try:
        CLI(net)
    finally:
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    main()