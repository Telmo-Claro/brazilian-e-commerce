# Profile

## Purpose
Profile a source table before any analysis or modelling is built on it.

## Inputs
- A CSV or tabular source supplied by the user.
- No modification of the source file.

## Workflow
1. Record shape, schema, data types, cardinality, missing values, exact duplicate rows, and a numeric summary.
2. Parse date/time fields safely and report any failures.
3. Inspect categorical frequencies and top values.
4. Inspect numeric distributions, outliers, and relationships.
5. Check internal consistency where obvious fields enable it.
6. Present findings with [high], [med], or [guess] evidence tags.

## Outputs
- A standalone HTML report for visual review.
- A brief summary of the verified limitations and anomalies.

## Never
- Modify or overwrite the source table.
- Impute, drop, encode, or otherwise clean data during profiling.
- Introduce model conclusions or business recommendations without a separate agreed request.
