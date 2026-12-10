# Roadmap: self-healing-sdn

Total effort: about 2–3 weeks part-time. Each phase ends with something you can demo. Tag it (`v0.1`, `v0.2`, …) when its "done when" test passes.

## Phase 0: Environment (half a day to a day)

Goal: a controller and a Mininet network that talk to each other.

- [ ] Install Mininet and Open vSwitch with `sudo apt install mininet openvswitch-switch`, then check with `sudo mn --test pingall`.
- [ ] Choose the controller framework. Ryu 4.34 is unmaintained, and current Python, setuptools and eventlet versions break its installation. Two options:
  - A) Use the course environment, where Ryu already works.
  - B) Use os-ken, the maintained fork of Ryu: `pip install os-ken`, run apps with `osken-manager`, and write imports with `os_ken` instead of `ryu`. The API is the same, so the course examples port over by renaming the imports. `requirements.txt` uses this option.
- [ ] Run the stock learning switch: `osken-manager os_ken.app.simple_switch_13` (or `ryu-manager ryu.app.simple_switch_13`), together with `sudo mn --topo linear,3 --controller remote --switch ovsk,protocols=OpenFlow13`.
- [ ] Inspect the flows: `sudo ovs-ofctl -O OpenFlow13 dump-flows s1`.

Done when: `pingall` succeeds and you can explain every entry in the flow dump.

Pitfall: a learning switch on a ring topology causes a broadcast storm. Phase 1 fixes exactly that.

## Phase 1: Topology discovery and loop-free routing (3–4 days)

Goal: your own controller forwards traffic on shortest paths in any topology, rings included.

- [ ] `topologies/ring.py` and `topologies/mesh.py`: parametrised topologies with one host per switch. Use `TCLink` so you can set bandwidth and delay later.
- [ ] `controller/topology.py`: start the controller with `--observe-links`. Listen to `EventSwitchEnter`, `EventLinkAdd` and `EventLinkDelete`, and keep a `networkx.Graph` that stores port numbers on its edges.
- [ ] Learn hosts from PacketIn (MAC → switch, port), and ignore LLDP frames.
- [ ] Answer ARP requests in the controller (proxy ARP) instead of flooding them, so rings never loop.
- [ ] `controller/routing.py`: compute the shortest path between two switches as a pure function with no controller imports.
- [ ] `controller/flows.py`: install per-destination flows along the path. Tag them with a cookie so you can delete them later, and add idle timeouts.
- [ ] `tests/test_routing.py`: unit tests on small graphs.

Done when: `pingall` passes with zero loss on a ring and on a six-switch mesh, and `dump-flows` shows only the flows you expect.

Concepts: OpenFlow match and actions, the table-miss entry, PacketIn and PacketOut, LLDP, ARP.

## Phase 2: Failure detection and reactive rerouting (3 days)

Goal: when a link goes down, traffic moves to another path automatically.

- [ ] Handle `EventOFPPortStatus` (port down) and `EventLinkDelete`, and remove the edge from the graph.
- [ ] Delete the flows that used the failed link (match them by cookie), then reinstall paths for the active host pairs.
- [ ] `experiments/recovery.py`: start `ping -i 0.01` between two hosts (Mininet runs as root, so short intervals work). Cut a link with `net.configLinkStatus('s1', 's2', 'down')` and compute the outage as lost packets × interval. Write one CSV row per run.
- [ ] Repeat 20 runs per topology.

Done when: the script prints the outage in milliseconds and `results/recovery_reactive.csv` contains 20 runs.

Note: in Mininet the controller sees a link cut immediately. In real networks, detection itself takes time (loss of signal, BFD, LLDP timeouts). Say so in the README.

## Phase 3: Proactive protection with fast-failover groups (2–3 days)

Goal: the switch moves to a backup path by itself, without asking the controller.

- [ ] In `routing.py`, compute a primary path and an edge-disjoint backup path. For example, remove the primary path's edges and search again.
- [ ] Install OpenFlow 1.3 fast-failover groups (`OFPGT_FF`) with one bucket per path and `watch_port` set on each bucket, and point the flows at the group.
- [ ] Rerun the recovery experiment and save the results as `results/recovery_ff.csv`.
- [ ] `experiments/plot.py`: draw a box plot of the outage, reactive vs. fast-failover.

Done when: the plot shows both methods over 20 runs each, and the README explains why fast-failover is faster.

Concepts: group tables, bucket liveness, local repair vs. global repair.

## Phase 4: Congestion-aware rerouting (3–4 days)

Goal: the controller moves flows away from a busy link.

- [ ] Give the links a bandwidth limit with `TCLink(bw=10)`.
- [ ] `controller/monitor.py`: send `OFPPortStatsRequest` every 1–2 seconds and turn the byte counters into link utilisation.
- [ ] `controller/healing.py`: when a link stays above a threshold (for example 80 % for three polls), move one flow to the least-loaded of the k shortest paths (`networkx.shortest_simple_paths`). Add hysteresis so flows don't bounce back and forth.
- [ ] Experiment: run two `iperf3` flows that share a link, and measure throughput with and without healing.

Done when: a plot shows link utilisation over time and the throughput gain, and flows don't oscillate.

Concepts: counters vs. rates, polling interval vs. reaction time, oscillation and hysteresis.

## Phase 5: Packaging and portfolio polish (2 days)

- [ ] `topologies/zoo.py`: load a real topology from the Internet Topology Zoo (GraphML) into Mininet, and run the recovery experiment on it.
- [ ] `make demo`: one command that starts a topology, cuts a link and prints the outage.
- [ ] CI is green: lint and unit tests (`.github/workflows/ci.yml`).
- [ ] README: a GIF of a link failure and its recovery, the two plots, and "what I learned".
- [ ] Tag `v1.0`.

## Stretch ideas

- Use OpenFlow meters or sFlow instead of polling, for faster detection.
- Compare against a link-state routing baseline, for example FRR in containers.
- Add a small REST API that shows the current graph and paths.
