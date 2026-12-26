# Week 4: Supply Chain Network Optimization Using Python

A Mixed-Integer Linear Programming (MILP) solution for optimizing a multi-echelon Indian FMCG supply chain network (**BharatFlow Logistics**) across 3 Manufacturing Plants, 4 Regional Warehouses, and 6 Retail Demand Hubs.

## Objective
Minimize total monthly network cost (Production + Fixed Warehouse Operating Cost + Inbound Freight + Outbound Freight) while satisfying plant capacity limits, warehouse throughput constraints, flow conservation, and 100% customer demand fulfillment.

## Repository Structure
```text
week4-supply-chain-optimization/
├── main.py                              # End-to-end execution script
├── requirements.txt                     # Python dependencies
├── data/
│   └── supply_chain_data.py             # Network nodes, capacities, costs, and transit times
├── src/
│   ├── optimize_network.py              # MILP formulation using SciPy HiGHS solver
│   └── visualize_results.py             # Publication-grade Matplotlib visualizations
└── outputs/
    ├── results/                         # Exported CSV tables (summary & optimal flows)
    └── charts/                          # Generated PNG visualizations
```

## Quick Start
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the optimization and generate charts
python main.py
```

## Scenarios Evaluated
1. **Baseline Optimal**: Standard monthly demand (32,000 units), all 4 warehouses available.
2. **Festive Surge (+25%)**: Peak seasonal demand (40,000 units) testing network capacity and economies of scale.
3. **Nagpur Hub Outage**: Simulates a regional disruption at `WH_Nagpur` to measure rerouting cost and lead-time resilience.
4. **Fuel Shock (+30% Freight)**: Evaluates cost elasticity under a 30% inbound/outbound freight rate hike.

## Tech Stack
- **Optimization**: `scipy.optimize.milp` (HiGHS MILP Solver)
- **Data Processing**: `NumPy`, `Pandas`
- **Visualization**: `Matplotlib`, `Seaborn`
