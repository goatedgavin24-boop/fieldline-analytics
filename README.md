# Fieldline Analytics

A lightweight, dependency-free Python toolkit for learning how team ratings and sports forecasts can be evaluated transparently.

## Features

- Elo team ratings with configurable update strength and home advantage.
- Sequential forecasting: every result is predicted before it updates team ratings.
- Brier score and log loss to measure forecast error.
- CSV input, JSON output, and built-in smoke tests.

## Quick start

Requires Python 3. No third-party packages.

Create a file named games.csv with results in chronological order. The following is synthetic example data:

```csv
home,away,home_score,away_score
Team A,Team B,3,1
Team B,Team C,2,2
Team C,Team A,0,1
```

Run:

```sh
python fieldline.py games.csv
python fieldline.py --self-test
```

The output reports the number of games, error metrics (lower is better), and final ratings. Input must contain only completed games, ordered oldest first, without duplicates.

## Scope and limitations

This is a new, experimental baseline based on Elo, not the production Fieldline Pro application. It does not include live feeds, injuries, player props, market odds, or separate draw probabilities. Ties count as half a win. Default parameters are illustrative, not optimized for a particular sport. No accuracy or adoption claims are made.

## Roadmap

- Sport-specific parameters and chronological validation.
- Calibration and detailed error analysis.
- Explicit draws, roster-aware features, and reproducible data ingestion.
- More automated tests, examples, and documentation.

Contributions and constructive feedback are welcome via GitHub issues and pull requests.

## License

MIT. See LICENSE.
