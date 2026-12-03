.RECIPEPREFIX := >

.PHONY: build test docker-test

build:
>docker build -t voiceguard-ai:local .

test:
>PYTHONPATH=src python3 -m unittest discover -s tests -v

docker-test: build
>docker run --rm voiceguard-ai:local
