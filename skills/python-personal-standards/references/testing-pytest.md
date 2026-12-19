# Testing with pytest

- Layout: `tests/` mirroring package; files `test_*.py`; one behavior per test, named by behavior.
- Plain `assert`; `pytest.raises(..., match=...)`; `pytest.approx` for floats (never for money: use `Decimal`).
- Parametrize instead of loops: `@pytest.mark.parametrize("raw, expected", [...], ids=[...])`.
- Fixtures: small, composable, narrowest scope that works; use `tmp_path` / `monkeypatch` / `capsys` built-ins.
  Shared ones in `conftest.py`. Factories over giant static fixtures.
- Mock only at boundaries (network, clock, filesystem edge). Prefer fakes; use `monkeypatch.setattr` or
  `unittest.mock.patch` where the name is looked up, not where defined.
- HTTP: `httpx.MockTransport` or `respx`; never hit the real network in unit tests.
- Time: inject a clock or freeze (`time-machine`); never `sleep` in tests.
- Data: tiny inline frames; Spark tests with `chispa`; golden files for parsers (saved raw HTML -> expected JSON).
- Test pure functions heavily; keep I/O wrappers thin and cover with a few integration tests (`@pytest.mark.integration`).
- Tests are Windows-safe: `Path`, `encoding="utf-8"`, no hardcoded `/tmp`.
- Run: `uv run pytest -v`; coverage is a signal, not a goal. Fix flaky tests, don't retry them.
- Ruff relaxes `S101`/`T20` in tests via per-file-ignores; `PT` rules are enabled.
