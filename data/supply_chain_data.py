"""
Supply Chain Network Dataset for BharatFlow Logistics (Multi-Echelon FMCG Network)
3 Manufacturing Plants -> 4 Regional Warehouses -> 6 Retail Demand Hubs
"""

PLANTS = ["Plant_Pune", "Plant_Ahmedabad", "Plant_Chennai"]
WAREHOUSES = ["WH_Mumbai", "WH_Delhi", "WH_Nagpur", "WH_Bengaluru"]
CUSTOMERS = [
    "Hub_Jaipur", "Hub_Kolkata", "Hub_Hyderabad",
    "Hub_Lucknow", "Hub_Kochi", "Hub_Indore"
]

# Monthly production capacity (units) and unit production cost (INR)
PLANT_CAPACITY = {
    "Plant_Pune": 18000,
    "Plant_Ahmedabad": 16000,
    "Plant_Chennai": 15000,
}

PRODUCTION_COST = {
    "Plant_Pune": 120,
    "Plant_Ahmedabad": 115,
    "Plant_Chennai": 118,
}

# Warehouse throughput capacity (units) and monthly fixed operating cost (INR)
WAREHOUSE_CAPACITY = {
    "WH_Mumbai": 15000,
    "WH_Delhi": 14000,
    "WH_Nagpur": 16000,
    "WH_Bengaluru": 14000,
}

WAREHOUSE_FIXED_COST = {
    "WH_Mumbai": 420000,
    "WH_Delhi": 390000,
    "WH_Nagpur": 310000,
    "WH_Bengaluru": 360000,
}

# Monthly customer demand (units) - Total = 32,000 units
CUSTOMER_DEMAND = {
    "Hub_Jaipur": 5500,
    "Hub_Kolkata": 6500,
    "Hub_Hyderabad": 6000,
    "Hub_Lucknow": 5000,
    "Hub_Kochi": 4200,
    "Hub_Indore": 4800,
}

# Inbound shipping cost (INR per unit): Plant -> Warehouse
INBOUND_COST = {
    ("Plant_Pune", "WH_Mumbai"): 12,
    ("Plant_Pune", "WH_Delhi"): 38,
    ("Plant_Pune", "WH_Nagpur"): 24,
    ("Plant_Pune", "WH_Bengaluru"): 26,
    ("Plant_Ahmedabad", "WH_Mumbai"): 18,
    ("Plant_Ahmedabad", "WH_Delhi"): 27,
    ("Plant_Ahmedabad", "WH_Nagpur"): 26,
    ("Plant_Ahmedabad", "WH_Bengaluru"): 42,
    ("Plant_Chennai", "WH_Mumbai"): 36,
    ("Plant_Chennai", "WH_Delhi"): 52,
    ("Plant_Chennai", "WH_Nagpur"): 30,
    ("Plant_Chennai", "WH_Bengaluru"): 14,
}

# Outbound shipping cost (INR per unit): Warehouse -> Customer Hub
OUTBOUND_COST = {
    ("WH_Mumbai", "Hub_Jaipur"): 30,
    ("WH_Mumbai", "Hub_Kolkata"): 48,
    ("WH_Mumbai", "Hub_Hyderabad"): 25,
    ("WH_Mumbai", "Hub_Lucknow"): 39,
    ("WH_Mumbai", "Hub_Kochi"): 34,
    ("WH_Mumbai", "Hub_Indore"): 20,
    ("WH_Delhi", "Hub_Jaipur"): 12,
    ("WH_Delhi", "Hub_Kolkata"): 36,
    ("WH_Delhi", "Hub_Hyderabad"): 40,
    ("WH_Delhi", "Hub_Lucknow"): 16,
    ("WH_Delhi", "Hub_Kochi"): 58,
    ("WH_Delhi", "Hub_Indore"): 24,
    ("WH_Nagpur", "Hub_Jaipur"): 26,
    ("WH_Nagpur", "Hub_Kolkata"): 28,
    ("WH_Nagpur", "Hub_Hyderabad"): 18,
    ("WH_Nagpur", "Hub_Lucknow"): 23,
    ("WH_Nagpur", "Hub_Kochi"): 38,
    ("WH_Nagpur", "Hub_Indore"): 15,
    ("WH_Bengaluru", "Hub_Jaipur"): 50,
    ("WH_Bengaluru", "Hub_Kolkata"): 42,
    ("WH_Bengaluru", "Hub_Hyderabad"): 17,
    ("WH_Bengaluru", "Hub_Lucknow"): 47,
    ("WH_Bengaluru", "Hub_Kochi"): 16,
    ("WH_Bengaluru", "Hub_Indore"): 37,
}

# Outbound transit lead time (hours): Warehouse -> Customer Hub
TRANSIT_TIME_HOURS = {
    ("WH_Mumbai", "Hub_Jaipur"): 28,
    ("WH_Mumbai", "Hub_Kolkata"): 44,
    ("WH_Mumbai", "Hub_Hyderabad"): 22,
    ("WH_Mumbai", "Hub_Lucknow"): 36,
    ("WH_Mumbai", "Hub_Kochi"): 32,
    ("WH_Mumbai", "Hub_Indore"): 18,
    ("WH_Delhi", "Hub_Jaipur"): 10,
    ("WH_Delhi", "Hub_Kolkata"): 34,
    ("WH_Delhi", "Hub_Hyderabad"): 38,
    ("WH_Delhi", "Hub_Lucknow"): 14,
    ("WH_Delhi", "Hub_Kochi"): 54,
    ("WH_Delhi", "Hub_Indore"): 22,
    ("WH_Nagpur", "Hub_Jaipur"): 24,
    ("WH_Nagpur", "Hub_Kolkata"): 26,
    ("WH_Nagpur", "Hub_Hyderabad"): 16,
    ("WH_Nagpur", "Hub_Lucknow"): 22,
    ("WH_Nagpur", "Hub_Kochi"): 36,
    ("WH_Nagpur", "Hub_Indore"): 14,
    ("WH_Bengaluru", "Hub_Jaipur"): 48,
    ("WH_Bengaluru", "Hub_Kolkata"): 40,
    ("WH_Bengaluru", "Hub_Hyderabad"): 15,
    ("WH_Bengaluru", "Hub_Lucknow"): 45,
    ("WH_Bengaluru", "Hub_Kochi"): 14,
    ("WH_Bengaluru", "Hub_Indore"): 35,
}
