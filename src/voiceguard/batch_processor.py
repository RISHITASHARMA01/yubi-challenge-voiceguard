from collections import deque
from concurrent.futures import ThreadPoolExecutor

from .schemas import ValidationError


class BatchProcessor:

    def __init__(
        self,
        service,
        workers=4,
        max_pending=32,
    ):

        if workers < 1 or workers > 64:
            raise ValueError("Invalid worker count")

        if max_pending < workers or max_pending > 4096:
            raise ValueError("Invalid queue capacity")

        self.service = service
        self.workers = workers
        self.max_pending = max_pending

    def process_one(self, payload):

        try:
            output = self.service.audit(payload)

            return {
                "status": "SUCCESS",
                **output,
            }

        except ValidationError:
            return {
                "status": "INVALID_INPUT",
            }

    def process(self, payloads):

        pending = deque()

        with ThreadPoolExecutor(
            max_workers=self.workers
        ) as executor:

            for payload in payloads:

                pending.append(
                    executor.submit(
                        self.process_one,
                        payload,
                    )
                )

                if len(pending) >= self.max_pending:
                    yield pending.popleft().result()

            while pending:
                yield pending.popleft().result()
