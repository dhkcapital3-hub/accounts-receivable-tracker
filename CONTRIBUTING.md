# Contributing

Thanks for looking — this is a small, focused tool, and issues from a
real collections cycle are worth more than new features.

## How to help

- **File an issue** for what your receivables actually need: the
  aging buckets, chase rules, or DSO definitions your business runs
  on. Include the shape of the problem if you can (anonymised is fine).
- **Report a bug** with the smallest input that reproduces it and
  the output you expected.
- **Open a pull request** for a fix or a small, well-tested addition.
  Keep it focused — one change per PR.

## Running the tests

```bash
pip install -e ".[dev]"
python -m pytest tests -q
```

Every change should keep the tests passing. New calculations need a
test that shows the exact numbers.

## Ground rules

- Every number must trace back to its inputs. No invented causes,
  no invented results.
- Draft commentary is always marked for human review.
- Never invent a reason a customer is late — the tool reports the
  days and the dollars, nothing more.
- No API keys, no network calls.
