"""Provided paired bootstrap so that every submission uses the same resampling."""
from random import Random


def paired_bootstrap_ci(base, cand, n: int = 2000, seed: int = 0, level: float = 0.90) -> tuple[float, float]:
    """Percentile CI, in percentage points, of v1 minus v0 over paired tasks.

    Pairs are matched by task_id and ordered by task_id, then resampled with
    random.Random(seed).choices. Percentiles use linear interpolation.
    """
    after = {row["task_id"]: row["passed"] for row in cand}
    differences = [int(after[row["task_id"]]) - int(row["passed"])
                   for row in sorted(base, key=lambda row: row["task_id"])]
    if not differences or n < 1 or not 0 < level < 1:
        raise ValueError("Tham số bootstrap không hợp lệ")
    rng = Random(seed)
    samples = sorted(100 * sum(rng.choices(differences, k=len(differences))) / len(differences) for _ in range(n))
    tail = (1 - level) / 2

    def percentile(p):
        point = (n - 1) * p
        lower = int(point)
        return samples[lower] + (point - lower) * (samples[min(lower + 1, n - 1)] - samples[lower])

    return percentile(tail), percentile(1 - tail)
