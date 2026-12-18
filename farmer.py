"""Two-stage crop planning with equally likely yield scenarios."""

from dataclasses import dataclass
from pathlib import Path
from statistics import mean

import gurobipy as gp
from gurobipy import GRB

SCENARIOS = ("optimistic", "expected", "pessimistic")


def read_instance(path=Path(__file__).with_name("Instance.txt")):
    """Read the course instance in wheat, corn, sugar beet order."""
    rows = [line.split() for line in Path(path).read_text().splitlines() if line.strip()]
    data = {key: values for key, *values in rows}
    if data.pop("Crop") != ["Wheat", "Corn", "SugarBeet"]:
        raise ValueError("Expected Wheat Corn SugarBeet in that order")
    return {
        key: tuple(float(n) for value in values for n in value.split(","))
        for key, values in data.items()
    }


@dataclass
class Plan:
    profit: float
    acres: tuple
    purchases: dict
    sales: dict


def solve(data, scenarios=SCENARIOS):
    """Share acreage across scenarios and adapt trades after harvest."""
    with gp.Model("farmer") as model:
        model.Params.OutputFlag = 0
        acres = model.addVars(3, name="acres")
        buy = model.addVars(scenarios, range(2), name="buy")
        sell = model.addVars(scenarios, range(4), name="sell")
        model.addConstr(acres.sum() <= data["Area"][0], name="land")
        planting = gp.quicksum(data["PlantingCost"][i] * acres[i] for i in range(3))
        trades = gp.LinExpr()
        for s in scenarios:
            yields = data[s.title() + "Yield"]
            for i in range(2):
                model.addConstr(
                    yields[i] * acres[i] + buy[s, i] - sell[s, i] >= data["Demand"][i],
                    name=f"feed_{s}_{i}",
                )
                trades -= data["PurchasePrice"][i] * buy[s, i]
            model.addConstr(sell[s, 2] + sell[s, 3] <= yields[2] * acres[2],
                            name=f"beets_{s}")
            model.addConstr(sell[s, 2] <= data["Threshold"][2], name=f"quota_{s}")
            trades += gp.quicksum(data["SellingPrice"][i] * sell[s, i] for i in range(4))

        model.setObjective(trades / len(scenarios) - planting, GRB.MAXIMIZE)
        model.optimize()
        if model.Status != GRB.OPTIMAL:
            raise RuntimeError(f"Gurobi stopped with status {model.Status}")
        return Plan(
            model.ObjVal,
            tuple(acres[i].X for i in range(3)),
            {s: tuple(buy[s, i].X for i in range(2)) for s in scenarios},
            {s: tuple(sell[s, i].X for i in range(4)) for s in scenarios},
        )


def compare(data):
    shared = solve(data)
    informed = {s: solve(data, (s,)) for s in SCENARIOS}
    perfect = mean(plan.profit for plan in informed.values())
    return shared, informed, perfect, perfect - shared.profit


def show(label, plan):
    print(f"{label:<15}" + "".join(f"{a:10.2f}" for a in plan.acres)
          + f"    ${plan.profit:,.2f}")
    for s in plan.sales:
        purchases = ", ".join(f"{v:g}" for v in plan.purchases[s])
        sales = ", ".join(f"{v:g}" for v in plan.sales[s])
        print(f"  {s:<12} buy ({purchases})   sell ({sales})")


def header():
    print("Plan                Wheat      Corn     Beets    Profit")
    print("Acres by crop. Trades in tons: buy (wheat, corn), sell (wheat, corn, quota beets, excess beets).")
