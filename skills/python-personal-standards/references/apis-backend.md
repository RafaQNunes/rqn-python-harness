# APIs and backend

## FastAPI
- Use `Annotated` dependencies: `db: Annotated[Session, Depends(get_db)]`; (B008 is configured to allow `Depends`/`Query`).
- Separate `schemas` (Pydantic) from persistence models; set `response_model` explicitly.
- Routers per domain; settings via `pydantic-settings` (`BaseSettings`), loaded once and injected.
- Lifespan context manager for startup/shutdown resources (not deprecated `on_event`).
- Errors: raise `HTTPException` or domain exceptions mapped by exception handlers; consistent error body.

## Async
- Never block the event loop: no `requests`, `time.sleep`, sync DB drivers, or heavy CPU in `async def`.
  Use `httpx.AsyncClient`, `asyncio.sleep`, async drivers, or `asyncio.to_thread` / sync `def` endpoints.
- Bound concurrency (`asyncio.Semaphore`, `TaskGroup`); always set timeouts (`asyncio.timeout`).

## Pydantic v2
- `model_validate`, `model_dump`; `ConfigDict(frozen=True)` for value objects; `Field` constraints over manual checks.
- Money fields: `Decimal` with `max_digits`/`decimal_places`, or integer cents.

## Persistence
- Parameterized queries only; transactions around multi-step writes; migrations with Alembic.

## Testing
- `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")` with `pytest-asyncio`/`anyio`.
- Override dependencies with `app.dependency_overrides`; clear it in fixture teardown.

## Security
- Validate all input via models; never log secrets; CORS allow-list explicit; auth via dependency.
