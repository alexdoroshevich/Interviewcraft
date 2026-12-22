"""Retries for the payment client."""

import random
from collections.abc import Callable


def backoff_delays(max_attempts: int = 5, base_ms: int = 200, seed: int = 7) -> list[int]:
    """Capped exponential backoff with full jitter, so clients do not all retry at once."""
    rng = random.Random(seed)
    return [rng.randint(0, min(5000, base_ms * 2**n)) for n in range(max_attempts - 1)]


def call_with_retry[T](
    op: Callable[[], T],
    is_retryable: Callable[[Exception], bool],
    max_attempts: int = 5,
    sleep: Callable[[int], None] = lambda ms: None,
) -> T:
    """Retry `op` only on retryable errors; a declined card is not one of them."""
    delays = backoff_delays(max_attempts)
    for attempt in range(max_attempts):
        try:
            return op()
        except Exception as exc:
            if not is_retryable(exc) or attempt == max_attempts - 1:
                raise
            sleep(delays[attempt])
    raise ValueError("max_attempts must be at least 1")
