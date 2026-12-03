FROM python@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src

COPY src/ /app/src/
COPY policies/ /app/policies/
COPY tests/ /app/tests/
COPY data/ /app/data/

RUN useradd --create-home --uid 10001 voiceguard

USER voiceguard

CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-v"]
