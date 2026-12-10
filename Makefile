MANAGER ?= osken-manager
TOPO ?= ring
SWITCHES ?= 4
RUNS ?= 20

.PHONY: help controller topo demo experiment plots test lint clean

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "} {printf "  %-12s %s\n", $$1, $$2}'

controller: ## Run the controller with LLDP link discovery (MANAGER=osken-manager|ryu-manager)
	$(MANAGER) --observe-links controller/app.py

topo: ## Start a Mininet topology (TOPO=ring|mesh|zoo, SWITCHES=n)
	sudo python3 topologies/run.py --topo $(TOPO) --switches $(SWITCHES)

demo: ## Start a topology, cut a link and print the outage
	sudo python3 experiments/recovery.py --topo $(TOPO) --runs 1

experiment: ## Recovery-time experiment, RUNS runs, CSV into results/
	sudo python3 experiments/recovery.py --topo $(TOPO) --runs $(RUNS) --out results/

plots: ## Turn results/*.csv into figures
	python experiments/plot.py results/

test: ## Unit tests (no Mininet needed)
	pytest -q

lint: ## Lint with ruff
	ruff check .

clean: ## Remove leftover Mininet state
	sudo mn -c
