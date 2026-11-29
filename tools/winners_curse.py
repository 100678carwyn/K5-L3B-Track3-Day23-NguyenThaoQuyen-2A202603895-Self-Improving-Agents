"""Estimate selection optimism for equally good candidates."""
import argparse
import random


def simulate(candidates=5, tasks=40, rate=.6, trials=5000, seed=2311):
    rng = random.Random(seed)
    best = [max(sum(rng.random() < rate for _ in range(tasks))
                for _ in range(candidates)) / tasks for _ in range(trials)]
    return {"true_rate": rate, "mean_best": sum(best) / trials, "trials": trials}


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description="Mô phỏng sai lệch do chọn ứng viên tốt nhất")
    parser.add_argument("--trials", type=int, default=5000)
    print(json.dumps(simulate(trials=parser.parse_args().trials)))
