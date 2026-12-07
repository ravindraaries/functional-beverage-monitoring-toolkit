# Functional Beverage Monitoring Toolkit

A small, dependency-free Python reference implementation for validating batch-associated beverage telemetry. It extends the [DEV Community introductory tutorial](https://dev.to/kbv_research/building-a-data-pipeline-for-functional-beverage-quality-monitoring-3obh) with configurable profiles, data-quality checks, a command-line report and automated tests.

**Important:** All sensor readings and rule limits in this project are synthetic illustrations. This is not a food safety, regulatory compliance, product stability or batch-release system. Actual thresholds must be established and validated by qualified professionals for each product and process.

## What it does

- Ingests a CSV of timestamped readings with batch, product, metric and unit fields.
- Loads product-specific demonstration rules from JSON.
- Flags missing fields, unknown metrics, mismatched units, invalid timestamps, non-finite values and conflicting event IDs.
- Recognizes exact repeated events and detects conflicting product identities within a batch.
- Exports event-level review findings and summary counts as JSON.
- Runs with Python 3.10+ and no third-party dependencies.

## Architecture

```mermaid
flowchart LR
    A[CSV sensor events] --> B[Field and identity validation]
    P[JSON demo profiles] --> C[Unit and range checks]
    B --> C
    C --> D[JSON findings and counts]
    D --> E[Human review]
```

The CSV is a local stand-in for a sensor stream; no live IoT integration is included.

## Quick start

From the repository root, run:

```bash
python monitor.py --input examples/readings.csv --profiles examples/profiles.json --output report.json
python -m unittest discover -s tests -v
```

The sample contains eight readings. Expected console output:

```json
{"duplicate": 1, "in_range": 3, "invalid": 2, "review": 2}
```

The JSON report contains all events and their classification. `in_range` means only that an individual reading matched its illustrative configured range; it does not mean a product is safe. Invalid and duplicate readings are reported, not silently counted as good readings. A successful command means a report was produced, not that all readings passed.

## Configuration and input format

The CSV schema is documented in [docs/data-model.md](docs/data-model.md). The example profiles use separate categories to illustrate configurable data models. Their limits are arbitrary teaching examples, not industry recommendations. Supply your own qualified, validated data definitions before considering any real-world integration.

## Industry applications and background

Different beverage categories can have different formulation, process and documentation requirements. The following research resources provide category context for the demonstration. They do not supply the synthetic readings or the example limits.

| Category | Potential data-model considerations | Market background |
| --- | --- | --- |
| Prebiotic soda | Formulation version, ingredient lots, fiber specification | [Prebiotic Soda Market](https://www.kbvresearch.com/prebiotic-soda-market/) |
| Probiotic water | Culture identity, storage history, validated laboratory measurements | [Probiotic Water Market](https://www.kbvresearch.com/probiotic-water-market/) |
| Botanical fermented beverages | Process stage, botanical inputs, fermentation observations | [Botanical Fermented Beverages Market](https://www.kbvresearch.com/botanical-fermented-beverages-market/) |
| Functional beverages | Product-specific metric configuration, packaging, traceability | [Functional Beverages Market](https://www.kbvresearch.com/functional-beverages-market/) |

The market links are KBV Research publications. The categories may overlap; they are examples, not a mutually exclusive market segmentation. No proprietary research data is included.

## Limitations and next steps

This reference implementation uses CSV files and in-memory state for a single run. For real deployments, investigate durable event identity, clock synchronization, authenticated ingestion, validated measurement units, calibration records, revision-controlled rules, traceability events, access control and independent food safety review. It does not establish causation, detect missing time-series readings, validate microbial viability, or certify legal compliance.

Further technical references:

- [Python CSV documentation](https://docs.python.org/3/library/csv.html)
- [Python unittest documentation](https://docs.python.org/3/library/unittest.html)
- [FDA Food Traceability Rule](https://www.fda.gov/food/food-safety-modernization-act-fsma/fsma-final-rule-requirements-additional-traceability-records-certain-foods) (scope and applicability vary by food and entity).

## Authorship and license

Prepared for KBV Research with AI assistance as an educational prototype. The included sample data is synthetic. See [LICENSE](LICENSE) for the proposed MIT terms for this repository's code and documentation; linked external materials remain subject to their own terms.
