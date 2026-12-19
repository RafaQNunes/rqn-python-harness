# Extraction and scraping

## HTTP
- `httpx.Client(timeout=httpx.Timeout(10.0, connect=5.0), follow_redirects=True)`; reuse one client; set a descriptive `User-Agent`.
- Retries: exponential backoff with jitter on 429/5xx/network errors; honor `Retry-After`; cap attempts.
  ```python
  delay = min(60.0, base * 2**attempt) * random.uniform(0.5, 1.5)
  ```
- Rate-limit politely (sleep between requests, small concurrency). Respect robots.txt and site terms.
- Prefer a documented/JSON API (inspect network tab) over HTML scraping.

## Architecture
- **Raw cache separate from parser**: fetch step writes raw responses (HTML/JSON) to `data/raw/`, keyed by
  `hashlib.md5(url.encode(), usedforsecurity=False).hexdigest()`; parser reads only from cache.
  Re-parsing never re-hits the network.
- **Checkpoint**: persist progress (done keys / cursor) after each unit so runs resume; write atomically
  (temp file then `Path.replace`).
- Parse into typed records (dataclass/Pydantic); keep selectors in one place; fail loudly on missing
  required fields and log a sample of the offending raw input.
- Store output as JSONL or parquet with a `fetched_at` UTC timestamp and source URL.

## Parsing
- `selectolax` or `lxml`/`BeautifulSoup` for HTML; never regex-parse HTML.
- Normalize text (strip, collapse whitespace, `unicodedata.normalize`); money to `Decimal` / cents.

## Browser automation (Playwright)
- Only when JS rendering or login is unavoidable. Reuse sessions via `storage_state`.
- Store auth state in `.auth/` (gitignored, outside tracked paths); never commit cookies or tokens.
- Wait on conditions (`expect`, `wait_for_selector`), not fixed sleeps; run headless in automation.

## Files / documents
- PDFs/Excel: pick the library by need (`pdfplumber`, `pypdf`, `openpyxl`/`calamine`); always open with explicit modes and `encoding="utf-8"` for text.
