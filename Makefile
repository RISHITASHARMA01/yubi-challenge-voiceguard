.RECIPEPREFIX := >

.PHONY: build test docker-test run audit

build:
>docker build -t voiceguard-ai:local .

test:
>PYTHONPATH=src python3 -m unittest discover -s tests -v

docker-test: build
>docker run --rm voiceguard-ai:local

audit:
>PYTHONPATH=src python3 -m voiceguard.main --input data/sample_calls.jsonl

run: build
>docker run --rm voiceguard-ai:local
>docker run --rm voiceguard-ai:local python -m voiceguard.main --input data/sample_calls.jsonl

.PHONY: run-local

run-local:
>PYTHONPATH=src python3 -m unittest discover -s tests -v
>PYTHONPATH=src python3 -m voiceguard.main --input data/sample_calls.jsonl

.PHONY: dashboard
dashboard:
>PYTHONPATH=src python3 -m dashboard.server
