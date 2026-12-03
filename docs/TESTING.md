# Chronos Testing Guide

How to set up a Python environment and run the Chronos test suite.

## Prerequisites

- Python 3.12 or newer. `pyproject.toml` sets `requires-python = ">=3.12"`.
- A git checkout of the repository.
- Optional: [`uv`](https://docs.astral.sh/uv/), which the installer prefers when available.

## Setup

### Contributor setup

From the repository root:

```bash
./install.sh
source .venv/bin/activate
```

`install.sh` creates `.venv`, then installs the project in editable mode with the
`[test]` extra (`-e '.[test]'`), using `uv` when present and falling back to `pip`.
The `test` extra is defined in `pyproject.toml` and currently contains `pytest`.

### Minimal uv setup

If you only need to run the tests and do not want the installer's shell setup:

```bash
uv sync --extra test
source .venv/bin/activate
```

`uv sync --extra test` creates `.venv` from `uv.lock` and installs the `test` extra.

## Running the test suite

`pytest` is configured in `pyproject.toml` to collect `test_*.py` files under
`tests/`, so no extra arguments are needed for collection.

### Full suite

From the repository root with the virtual environment active:

```bash
pytest tests/ -q
```

A full run on a clean checkout takes roughly 20-30 seconds. On this branch the
result is:

```text
=========================== short test summary info ============================
FAILED tests/test_slm_resolver.py::test_slm_resolver_with_natural_words_prompt
FAILED tests/test_slm_resolver.py::test_slm_resolver_graph_recursion_natural_words
2 failed, 99 passed, 1 warning in 27.62s
```

Those two tests drive `LocalSLMResolver` with the `agy` backend, which depends on
an external CLI and is not available on every machine. They already fail on
`origin/master`; the rest of the suite is expected to pass.

To run everything except those two environment-dependent tests, use the same
`--deselect` flags as the repository's own `factory/checks.sh`:

```bash
pytest tests/ -q \
  --deselect tests/test_slm_resolver.py::test_slm_resolver_with_natural_words_prompt \
  --deselect tests/test_slm_resolver.py::test_slm_resolver_graph_recursion_natural_words
```

Expected result:

```text
99 passed, 2 deselected, 1 warning in 18.17s
```

### A single file

```bash
pytest tests/test_security.py -q
```

Expected result:

```text
4 passed in 0.08s
```

### Running a single test

Pass the test's node id to run exactly one test:

```bash
pytest tests/test_coordination.py::test_lease_renewal -q
```

Expected result:

```text
1 passed in 0.03s
```

Alternatively, use `-k` to select tests by name:

```bash
pytest tests/test_coordination.py -q -k test_lease_renewal
```

Expected result:

```text
1 passed, 4 deselected in 0.03s
```

## Suite layout

- `tests/` holds the unit and integration test modules (for example
  `test_security.py`, `test_coordination.py`, and `test_memory_store.py`).
- `tests/security/test_security_vectors.py` holds the security vector tests.
- `tests/conftest.py` provides the shared `temp_repo` and `memory_db` fixtures.

Exact pass counts and runtimes vary by machine; the figures above come from a
full run of this branch.
