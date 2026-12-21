"""Fieldline Analytics: dependency-free Elo forecasting and walk-forward scoring.

Run: python fieldline.py games.csv
CSV columns: home,away,home_score,away_score (oldest game first).
Run: python fieldline.py --self-test
"""
import argparse
import csv
import json
import math
from collections import defaultdict


class EloModel:
    def __init__(self, k=24.0, home_advantage=50.0):
        if not math.isfinite(k) or k <= 0 or not math.isfinite(home_advantage):
            raise ValueError("Invalid model parameters")
        self.k = k
        self.home_advantage = home_advantage
        self.ratings = defaultdict(lambda: 1500.0)

    def predict(self, home, away):
        """Estimate home win probability, counting ties as half a win."""
        if not home or not away or home == away:
            raise ValueError("Teams must be distinct and nonempty")
        difference = self.ratings[home] + self.home_advantage - self.ratings[away]
        exponent = max(-300, min(300, -difference / 400))
        return 1 / (1 + 10 ** exponent)

    def update(self, home, away, home_score, away_score):
        if not all(math.isfinite(s) and s >= 0 for s in (home_score, away_score)):
            raise ValueError("Scores must be finite and nonnegative")
        probability = self.predict(home, away)
        actual = 1.0 if home_score > away_score else 0.0 if home_score < away_score else 0.5
        change = self.k * (actual - probability)
        self.ratings[home] += change
        self.ratings[away] -= change
        return probability, actual


def evaluate(games, model=None):
    """Predict before updating each game, avoiding future-result leakage."""
    model = model if model is not None else EloModel()
    count = 0
    brier = log_loss = 0.0
    for home, away, home_score, away_score in games:
        p, actual = model.update(home, away, home_score, away_score)
        clipped = max(1e-12, min(1 - 1e-12, p))
        brier += (p - actual) ** 2
        log_loss -= actual * math.log(clipped) + (1 - actual) * math.log(1 - clipped)
        count += 1
    if not count:
        raise ValueError("At least one game is required")
    return {"games": count, "brier_score": brier / count,
            "log_loss": log_loss / count,
            "ratings": dict(sorted(model.ratings.items(), key=lambda t: -t[1]))}


def read_games(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        required = {"home", "away", "home_score", "away_score"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("CSV requires home, away, home_score, away_score")
        for row in reader:
            yield (row["home"].strip(), row["away"].strip(),
                   float(row["home_score"]), float(row["away_score"]))


def self_test():
    model = EloModel(home_advantage=0)
    assert model.predict("A", "B") == 0.5
    p, actual = model.update("A", "B", 3, 1)
    assert (p, actual) == (0.5, 1.0)
    assert model.ratings["A"] == 1512 and model.ratings["B"] == 1488
    assert model.predict("A", "B") > 0.5
    result = evaluate([("A", "B", 1, 0)], EloModel(home_advantage=0))
    assert result["brier_score"] == 0.25
    assert math.isclose(result["log_loss"], math.log(2))
    print("Self-tests passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", nargs="?")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.csv_file:
        print(json.dumps(evaluate(read_games(args.csv_file)), indent=2))
    else:
        parser.error("Provide a CSV file or --self-test")
