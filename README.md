# The farmer’s problem

How should a farmer divide 500 acres among wheat, corn, and sugar beets before knowing the harvest? This two-stage stochastic linear program uses Python and Gurobi to compare a single planting plan with plans chosen after learning the yields.

Developed for **IE 3051: Large-Scale and Computational Optimization** at the University of Pittsburgh, Spring 2024 · Assignment 1, Problem 2.

## What is a perfect forecast worth?

The optimal planting plan earns **\$108,390** in expected profit. Knowing the yields before planting would raise expected profit to **\$115,405.56**, a gain of **\$7,015.56**.

| Information at planting | Wheat (acres) | Corn (acres) | Sugar beets (acres) | Profit |
| --- | ---: | ---: | ---: | ---: |
| Yields unknown, shared plan | 170 | 80 | 250 | \$108,390.00 |
| Optimistic yields known | 183.33 | 66.67 | 250 | \$167,666.67 |
| Average yields known | 120 | 80 | 300 | \$118,600.00 |
| Pessimistic yields known | 100 | 25 | 375 | \$59,950.00 |

The first row shows an average over three equally likely harvests. Each remaining row shows the best outcome for one known harvest. With perfect information, the farmer can always use the shared plan, so the value of information cannot be negative. It is zero if one planting plan is optimal in every scenario with positive probability.

The assignment reports \$7,015.67 because it rounds the optimistic profit to \$167,667 before averaging. The code keeps full precision until display.

## Run the models

Tested with Python 3.13 and Gurobi 12.0.1. Use a Gurobi license that supports these small linear programs. From the repository root on macOS or Linux, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python AllScenarios.py
python -m unittest -v
```

[AllScenarios.py](AllScenarios.py) prints the four plans, harvest trades, and value of perfect information. To inspect a single known harvest, run [OneScenario.py](OneScenario.py) with one of the following arguments. Omitting the argument selects the pessimistic scenario.

```bash
python OneScenario.py optimistic
python OneScenario.py expected
python OneScenario.py pessimistic
```

Here, `expected` means the average yield is known in advance. The stochastic model considers all three yields together.

## How the decisions work

**Before planting**, the farmer chooses continuous acreage for each crop, subject to the 500-acre limit. Planting costs are paid once.

**After harvest**, the farmer can buy grain to meet feed requirements and sell surplus production. For example, the shared plan puts 80 acres into corn. The farm needs 240 tons. An optimistic harvest produces 288 tons, leaving 48 to sell. A pessimistic harvest produces 192 tons, requiring a purchase of 48.

| Input | Wheat | Corn | Sugar beets |
| --- | ---: | ---: | ---: |
| Planting cost per acre | \$150 | \$230 | \$260 |
| Feed required (tons) | 200 | 240 | 0 |
| Purchase price per ton | \$238 | \$210 | — |
| Sale price per ton | \$170 | \$150 | \$36 for the first 6,000 tons, then \$10 |
| Optimistic yield (tons/acre) | 3 | 3.6 | 24 |
| Average yield (tons/acre) | 2.5 | 3 | 20 |
| Pessimistic yield (tons/acre) | 2 | 2.4 | 16 |

[farmer.py](farmer.py) reads [Instance.txt](Instance.txt) and maximizes average sales revenue less average purchase costs and planting costs. Acreage is shared across scenarios. Each scenario has its own purchases and sales. The same formulation solves each known harvest by restricting the scenario set to one outcome.

[Tests](test_farmer.py) check the planting plan, profit benchmarks, value of information, feed requirements, land limit, and sugar beet quota.
