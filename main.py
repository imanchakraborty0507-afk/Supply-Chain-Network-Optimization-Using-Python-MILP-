import os
import pandas as pd
from src.optimize_network import run_all_scenarios
from src.visualize_results import generate_all_charts


def main():
    os.makedirs("outputs/results", exist_ok=True)
    os.makedirs("outputs/charts", exist_ok=True)

    print("Running BharatFlow Logistics Supply Chain Network Optimization (MILP)...")
    results = run_all_scenarios()

    summary_rows = []
    for r in results:
        summary_rows.append({
            "Scenario": r["scenario"],
            "Total_Demand_Units": r["total_demand"],
            "Open_Warehouses": ", ".join(r["open_warehouses"]),
            "Production_Cost_INR": r["production_cost"],
            "Fixed_Facility_Cost_INR": r["fixed_cost"],
            "Inbound_Cost_INR": r["inbound_cost"],
            "Outbound_Cost_INR": r["outbound_cost"],
            "Total_Logistics_Cost_INR": r["logistics_cost"],
            "Total_Network_Cost_INR": r["total_cost"],
            "Cost_Per_Unit_INR": r["cost_per_unit"],
            "Avg_Lead_Time_Hours": r["avg_lead_time_hrs"],
        })

    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv("outputs/results/scenario_comparison_summary.csv", index=False)
    results[0]["inbound_flows"].to_csv("outputs/results/baseline_inbound_flows.csv", index=False)
    results[0]["outbound_flows"].to_csv("outputs/results/baseline_outbound_flows.csv", index=False)

    print("\n=== SCENARIO COMPARISON SUMMARY ===")
    print(summary_df[["Scenario", "Open_Warehouses", "Total_Logistics_Cost_INR", "Cost_Per_Unit_INR", "Avg_Lead_Time_Hours"]].to_string(index=False))

    generate_all_charts(results, chart_dir="outputs/charts")
    print("\nAll CSV results and 4 charts saved successfully in outputs/.")


if __name__ == "__main__":
    main()
