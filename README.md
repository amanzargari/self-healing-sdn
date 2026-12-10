# self-healing-sdn

A Ryu SDN controller that discovers the topology, routes traffic on shortest paths, and repairs the network by itself when a link fails or gets congested. The project measures recovery time and compares reactive rerouting with OpenFlow fast-failover groups.

> Status: work in progress. See [ROADMAP.md](ROADMAP.md).

## Why

In a closed loop, the network is observed, analysed and corrected without a human in the way. This project builds that loop at the smallest useful scale, then measures how fast it reacts.

## Architecture

```mermaid
flowchart LR
  subgraph net["Mininet (Open vSwitch)"]
    S1((s1)) --- S2((s2))
    S2 --- S3((s3))
    S3 --- S4((s4))
    S4 --- S1
  end
  subgraph ctl["Controller (Ryu / os-ken)"]
    D["Topology discovery<br/>LLDP + host learning"] --> G[("Graph<br/>networkx")]
    M["Monitor<br/>port statistics"] --> G
    G --> R["Path computation<br/>shortest, disjoint, k-shortest"]
    R --> F["Flow and group installer"]
  end
  F -->|OpenFlow 1.3| S1
  S2 -->|PacketIn, PortStatus| D
  S3 -->|port stats| M
```

## Features (planned)

- Topology discovery with LLDP, and host learning from PacketIn
- Loop-free shortest-path forwarding with proxy ARP
- Reactive rerouting when a link fails
- Proactive protection with fast-failover groups (OpenFlow 1.3)
- Congestion-aware rerouting based on port statistics
- Recovery-time and throughput experiments, with plots

## Quickstart

```bash
# Controller environment (see ROADMAP, Phase 0)
uv venv .venv && source .venv/bin/activate
uv pip install -r requirements.txt

make controller          # terminal A
make topo TOPO=ring      # terminal B
make demo                # cut a link and print the outage
```

## Repository layout

```
self-healing-sdn/
├── controller/          # SDN controller apps
│   ├── app.py           # entry point that wires the modules together
│   ├── topology.py      # LLDP links, host table, networkx graph
│   ├── routing.py       # shortest, edge-disjoint and k-shortest paths (pure Python, unit-tested)
│   ├── flows.py         # flow and group installation, one cookie per path
│   ├── monitor.py       # port-stats polling and link utilisation
│   └── healing.py       # reactions to failures and congestion
├── topologies/          # Mininet topologies: ring, mesh, Topology Zoo loader
├── experiments/         # recovery-time and congestion experiments, plotting
├── results/             # CSV results and figures (committed)
├── tests/               # unit tests for routing.py (no Mininet needed)
├── docs/                # design notes and figures
├── .github/workflows/ci.yml
├── Makefile
└── requirements.txt
```

## Results

_Coming soon: recovery time (reactive vs. fast-failover) and throughput under congestion._

## What I learned

_Written at the end of each phase._

## License

MIT
