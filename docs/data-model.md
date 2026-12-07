# Input data model

| Field | Meaning | Example |
| --- | --- | --- |
| event_id | Unique event identifier within an input run | E01 |
| batch_id | Production batch identifier | B001 |
| product | Product profile identifier | prebiotic_soda |
| timestamp | ISO 8601 timestamp with timezone | 2026-12-07T09:00:00Z |
| metric | Configured measurement type | temperature |
| value | Finite numeric observation | 4.2 |
| unit | Exact configured unit token | C |

## Evaluation semantics

- `invalid`: missing field, conflicting identifier, invalid number or timestamp, unknown metric or mismatched unit.
- `duplicate`: exact repeat of the first complete event with that identifier; it is not counted again as a measurement.
- `review`: value falls outside the illustrative configured inclusive range.
- `in_range`: value falls within that range. This is not a batch approval or food safety assessment.

A batch identifier is mapped to its product when its first valid configured observation is received. Units are compared exactly; no unit conversion is performed. The system does not verify calibration, statistical significance, collection intervals or instrument accuracy.

## Extending the prototype

Production integrations would need persistent event keys, controlled profile versions, sensor provenance, authorized users, explicit time-series completeness rules and a separately validated process for escalation and release. Use the example only for software experimentation.
