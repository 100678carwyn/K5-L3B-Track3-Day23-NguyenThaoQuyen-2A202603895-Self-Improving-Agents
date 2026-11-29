"""Illustrative drift alerts and pass-at-k / pass-all-k."""
import json


def alerts(values=(.94, .91, .84, .79), threshold=.85):
    return [{"week": i, "rate": value, "alert": value < threshold}
            for i, value in enumerate(values, 1)]


def reliability(matrix):
    if not matrix or not matrix[0] or any(len(row) != len(matrix[0]) for row in matrix):
        raise ValueError("Ma trận lượt chạy không hợp lệ")
    return {"pass_at_k": sum(map(any, matrix)) / len(matrix), "pass_all_k": sum(map(all, matrix)) / len(matrix)}


if __name__ == "__main__":
    print(json.dumps(alerts()))
