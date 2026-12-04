FROM python@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src

COPY --chmod=755 src/ /app/src/
COPY --chmod=755 policies/ /app/policies/
COPY --chmod=755 tests/ /app/tests/
COPY --chmod=755 data/ /app/data/

RUN useradd --no-create-home --uid 10001 voiceguard

COPY --chmod=755 evaluation/dataset.jsonl /app/evaluation/dataset.jsonl

USER voiceguard

CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-v"]
