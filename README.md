# Fintech Financial Analytics System

A reproducible financial planning workbench for a fictional payments business. Python standard library, standalone HTML dashboard and automated tests.

![Cash balance by scenario](preview.svg)

## Features
- Monthly payment volume, net revenue, variable cost, contribution and cash projections.
- Downside, base and upside scenarios over 12 months.
- Break-even volume and first negative cash month.
- HTML dashboard with charts and monthly tables.

## Transaction analysis
The SQLite example aggregates 410 fictional transactions by month and merchant. Run python3 payments_analytics.py to generate payments-report.html. Inspect the SQL query and tests in payments_analytics.py and test_payments.py.

## Run locally
Run python3 system.py and open dashboard.html. Run python3 -m unittest -v to validate the model. Python 3.10+ is recommended. Change assumptions in scenarios() to explore alternatives. Use python3 system.py --output my-report to write reports elsewhere.

## Model and interpretation
Revenue = volume × net basis points / 10,000. Variable cost uses the same volume basis. Contribution = revenue minus variable cost. Net cash = contribution minus fixed costs. Closing cash = opening cash plus net cash.

In the base first month, 5,000,000 of volume at 9.2 bp produces 4,600 revenue. Variable costs of 1,600 leave 3,000 contribution. After 4,000 fixed costs, closing cash falls from 18,000 to 17,000. Break-even volume is approximately 6,666,667 at the assumed spread.

## Validation and limits
Nine automated tests cover arithmetic, cash roll-forward, break-even, scenario ordering, invalid inputs and report generation. All figures are synthetic and use a single unspecified currency. Cash collection and payment are assumed immediate. Tax, financing, capital expenditure and working-capital timing are excluded. This is an educational planning prototype, not a production banking system or investment advice.

## Files
- [Model and report generator](system.py)
- [Automated tests](test_system.py)
- [Dashboard](dashboard.html)
- [Scenario chart](preview.svg)
