# Reproducibility Verification

## Policy version

1.2.0

## Verified execution results

- Docker automated tests: 85/85 passed.
- Docker test execution: 0.587 seconds.
- Sample conversations: 10/10 processed.
- Invalid sample calls: 0.
- Duplicate sample calls: 0.
- Cached end-to-end execution: 2.058 seconds.

## Sample decisions

- PASS: 3
- BLOCK: 3
- FLAG: 3
- REVIEW: 1

## Docker build observations

First uncached build: 84.09 seconds.

Second uncached build: 1034.22 seconds.

The second build spent approximately 1028 seconds
retrieving base-image metadata.

Docker registry availability and network conditions
can affect initial setup time.

## Execution alternatives

Docker execution:

    make run

Local execution with compatible Python:

    make run-local

Dashboard:

    make dashboard

The core implementation uses Python standard-library
modules and does not require external Python packages.

## Final local execution verification

- Policy version: 1.2.0
- Automated tests: 85/85 passed
- Test execution: 0.229 seconds
- End-to-end execution: 0.359 seconds
- Sample calls processed: 10/10
- Invalid calls: 0
- Duplicate calls: 0
- Development dataset checksum: PASS
- Holdout dataset checksum: PASS
