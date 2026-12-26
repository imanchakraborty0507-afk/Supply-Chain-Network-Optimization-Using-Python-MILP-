"""
Multi-Echelon Supply Chain Network Optimizer using SciPy MILP (HiGHS Solver).
Optimizes total network cost (Production + Fixed Facility + Inbound + Outbound)
subject to capacity, flow conservation, demand fulfillment, and delivery SLA constraints.
"""

import numpy as np
import pandas as pd
from scipy.optimize import milp, LinearConstraint, Bounds
from data.supply_chain_data import (
    PLANTS, WAREHOUSES, CUSTOMERS,
    PLANT_CAPACITY, PRODUCTION_COST,
    WAREHOUSE_CAPACITY, WAREHOUSE_FIXED_COST,
    CUSTOMER_DEMAND, INBOUND_COST, OUTBOUND_COST, TRANSIT_TIME_HOURS
)


def solve_supply_chain(
    scenario_name="1. Baseline Optimal",
    demand_multiplier=1.0,
    freight_multiplier=1.0,
    closed_warehouses=None,
    max_avg_lead_time=None,
):
    """
    Formulates and solves the Capacitated Multi-Echelon Supply Chain MILP.

    Decision Variables:
      - x[p, w] >= 0 : Continuous units shipped from Plant p to Warehouse w
      - z[w, c] >= 0 : Continuous units shipped from Warehouse w to Customer c
      - y[w] in {0,1}: Binary variable (1 if Warehouse w is open, 0 otherwise)
    """
    closed_warehouses = set(closed_warehouses or [])
    n_p, n_w, n_c = len(PLANTS), len(WAREHOUSES), len(CUSTOMERS)

    n_in = n_p * n_w
    n_out = n_w * n_c
    n_vars = n_in + n_out + n_w

    def idx_in(pi, wi):
        return pi * n_w + wi

    def idx_out(wi, ci):
        return n_in + wi * n_c + ci

    def idx_y(wi):
        return n_in + n_out + wi

    # Scaled customer demand
    demands = {c: int(round(CUSTOMER_DEMAND[c] * demand_multiplier)) for c in CUSTOMERS}
    total_demand = sum(demands.values())

    # Objective function coefficients: minimize total cost
    c_obj = np.zeros(n_vars)
    for pi, p in enumerate(PLANTS):
        for wi, w in enumerate(WAREHOUSES):
            c_obj[idx_in(pi, wi)] = PRODUCTION_COST[p] + INBOUND_COST[(p, w)] * freight_multiplier

    for wi, w in enumerate(WAREHOUSES):
        for ci, c in enumerate(CUSTOMERS):
            c_obj[idx_out(wi, ci)] = OUTBOUND_COST[(w, c)] * freight_multiplier

    for wi, w in enumerate(WAREHOUSES):
        c_obj[idx_y(wi)] = WAREHOUSE_FIXED_COST[w]

    # Integrality: 0 = continuous flows, 1 = binary warehouse open/close
    integrality = np.zeros(n_vars, dtype=int)
    for wi in range(n_w):
        integrality[idx_y(wi)] = 1

    # Variable bounds
    lb = np.zeros(n_vars)
    ub = np.full(n_vars, np.inf)
    for wi, w in enumerate(WAREHOUSES):
        ub[idx_y(wi)] = 0.0 if w in closed_warehouses else 1.0

    # Linear constraints
    A_rows, b_l, b_u = [], [], []

    # Constraint 1: Plant production capacity: sum_w x[p, w] <= PlantCap[p]
    for pi, p in enumerate(PLANTS):
        row = np.zeros(n_vars)
        for wi in range(n_w):
            row[idx_in(pi, wi)] = 1.0
        A_rows.append(row)
        b_l.append(-np.inf)
        b_u.append(PLANT_CAPACITY[p])

    # Constraint 2: Warehouse capacity & open linkage: sum_p x[p, w] - WHCap[w] * y[w] <= 0
    for wi, w in enumerate(WAREHOUSES):
        row = np.zeros(n_vars)
        for pi in range(n_p):
            row[idx_in(pi, wi)] = 1.0
        row[idx_y(wi)] = -WAREHOUSE_CAPACITY[w]
        A_rows.append(row)
        b_l.append(-np.inf)
        b_u.append(0.0)

    # Constraint 3: Flow conservation at warehouses: sum_p x[p, w] - sum_c z[w, c] == 0
    for wi, w in enumerate(WAREHOUSES):
        row = np.zeros(n_vars)
        for pi in range(n_p):
            row[idx_in(pi, wi)] = 1.0
        for ci in range(n_c):
            row[idx_out(wi, ci)] = -1.0
        A_rows.append(row)
        b_l.append(0.0)
        b_u.append(0.0)

    # Constraint 4: Customer demand fulfillment: sum_w z[w, c] == Demand[c]
    for ci, c in enumerate(CUSTOMERS):
        row = np.zeros(n_vars)
        for wi in range(n_w):
            row[idx_out(wi, ci)] = 1.0
        A_rows.append(row)
        b_l.append(demands[c])
        b_u.append(demands[c])

    # Constraint 5 (Optional): Weighted average delivery lead time <= SLA target
    if max_avg_lead_time is not None:
        row = np.zeros(n_vars)
        for wi, w in enumerate(WAREHOUSES):
            for ci, c in enumerate(CUSTOMERS):
                row[idx_out(wi, ci)] = TRANSIT_TIME_HOURS[(w, c)]
        A_rows.append(row)
        b_l.append(-np.inf)
        b_u.append(max_avg_lead_time * total_demand)

    constraints = LinearConstraint(np.array(A_rows), b_l, b_u)
    bounds = Bounds(lb, ub)

    # Solve using SciPy HiGHS MILP solver
    res = milp(c=c_obj, integrality=integrality, bounds=bounds, constraints=constraints)
    if not res.success:
        raise RuntimeError(f"Optimization failed for {scenario_name}: {res.message}")

    sol = res.x

    # Cost breakdowns
    prod_cost = sum(
        sol[idx_in(pi, wi)] * PRODUCTION_COST[p]
        for pi, p in enumerate(PLANTS)
        for wi, w in enumerate(WAREHOUSES)
    )
    inbound_cost = sum(
        sol[idx_in(pi, wi)] * INBOUND_COST[(p, w)] * freight_multiplier
        for pi, p in enumerate(PLANTS)
        for wi, w in enumerate(WAREHOUSES)
    )
    outbound_cost = sum(
        sol[idx_out(wi, ci)] * OUTBOUND_COST[(w, c)] * freight_multiplier
        for wi, w in enumerate(WAREHOUSES)
        for ci, c in enumerate(CUSTOMERS)
    )
    fixed_cost = sum(
        round(sol[idx_y(wi)]) * WAREHOUSE_FIXED_COST[w]
        for wi, w in enumerate(WAREHOUSES)
    )
    total_cost = prod_cost + inbound_cost + outbound_cost + fixed_cost

    weighted_hours = sum(
        sol[idx_out(wi, ci)] * TRANSIT_TIME_HOURS[(w, c)]
        for wi, w in enumerate(WAREHOUSES)
        for ci, c in enumerate(CUSTOMERS)
    )
    avg_lead_time = weighted_hours / total_demand
    open_wh = [w for wi, w in enumerate(WAREHOUSES) if round(sol[idx_y(wi)]) == 1]

    inbound_flows = []
    for pi, p in enumerate(PLANTS):
        for wi, w in enumerate(WAREHOUSES):
            qty = sol[idx_in(pi, wi)]
            if qty > 1e-4:
                inbound_flows.append({
                    "Plant": p,
                    "Warehouse": w,
                    "Units": round(qty, 1),
                    "Inbound_Cost_INR": round(qty * INBOUND_COST[(p, w)] * freight_multiplier, 2),
                })

    outbound_flows = []
    for wi, w in enumerate(WAREHOUSES):
        for ci, c in enumerate(CUSTOMERS):
            qty = sol[idx_out(wi, ci)]
            if qty > 1e-4:
                outbound_flows.append({
                    "Warehouse": w,
                    "Customer": c,
                    "Units": round(qty, 1),
                    "Outbound_Cost_INR": round(qty * OUTBOUND_COST[(w, c)] * freight_multiplier, 2),
                    "Transit_Hours": TRANSIT_TIME_HOURS[(w, c)],
                })

    wh_util = {
        w: round((sum(sol[idx_in(pi, wi)] for pi in range(n_p)) / WAREHOUSE_CAPACITY[w]) * 100.0, 2)
        for wi, w in enumerate(WAREHOUSES)
    }
    plant_util = {
        p: round((sum(sol[idx_in(pi, wi)] for wi in range(n_w)) / PLANT_CAPACITY[p]) * 100.0, 2)
        for pi, p in enumerate(PLANTS)
    }

    return {
        "scenario": scenario_name,
        "status": "Optimal",
        "total_demand": total_demand,
        "open_warehouses": open_wh,
        "num_open_warehouses": len(open_wh),
        "production_cost": round(prod_cost, 2),
        "fixed_cost": round(fixed_cost, 2),
        "inbound_cost": round(inbound_cost, 2),
        "outbound_cost": round(outbound_cost, 2),
        "logistics_cost": round(fixed_cost + inbound_cost + outbound_cost, 2),
        "total_cost": round(total_cost, 2),
        "cost_per_unit": round(total_cost / total_demand, 2),
        "avg_lead_time_hrs": round(avg_lead_time, 2),
        "warehouse_utilization": wh_util,
        "plant_utilization": plant_util,
        "inbound_flows": pd.DataFrame(inbound_flows),
        "outbound_flows": pd.DataFrame(outbound_flows),
    }


def run_all_scenarios():
    """Executes 4 strategic logistics scenarios for comparative sensitivity analysis."""
    return [
        solve_supply_chain(
            scenario_name="1. Baseline Optimal",
            demand_multiplier=1.0,
            freight_multiplier=1.0,
        ),
        solve_supply_chain(
            scenario_name="2. Festive Surge (+25%)",
            demand_multiplier=1.25,
            freight_multiplier=1.0,
        ),
        solve_supply_chain(
            scenario_name="3. Nagpur Hub Outage",
            demand_multiplier=1.0,
            freight_multiplier=1.0,
            closed_warehouses=["WH_Nagpur"],
        ),
        solve_supply_chain(
            scenario_name="4. Fuel Shock (+30% Freight)",
            demand_multiplier=1.0,
            freight_multiplier=1.30,
        ),
    ]
