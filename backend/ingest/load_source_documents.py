"""Load converted SEC filings from data/markdown into source_documents.

Reads data/downloads/manifest.json for filing metadata, reads the matching
converted Markdown file from data/markdown (same relative path, .md extension),
and upserts one source_documents row per filing keyed on accession_number.
"""

import asyncio
import json
import sys
import uuid
from datetime import UTC, date, datetime
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from database.supabase import get_service_role_client

SOURCE_DOCUMENTS_TABLE = "source_documents"

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_ROOT = REPO_ROOT / "data"
DOWNLOADS_ROOT = DATA_ROOT / "downloads"
MARKDOWN_ROOT = DATA_ROOT / "markdown"
MANIFEST_PATH = DOWNLOADS_ROOT / "manifest.json"


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    return date.fromisoformat(value)


def _fiscal_year(
    filing_date: date | None, report_date: date | None
) -> int | None:
    chosen = report_date or filing_date
    return chosen.year if chosen is not None else None


def _markdown_path_for(local_path: str) -> Path:
    relative_html_path = Path(local_path)
    relative_markdown_path = relative_html_path.with_suffix(".md")
    return MARKDOWN_ROOT / relative_markdown_path


def _source_document_row(filing: dict, ingested_at: datetime) -> dict:
    filing_date = _parse_date(filing["filing_date"])
    report_date = _parse_date(filing.get("report_date"))

    local_path = filing["local_path"].replace("\\", "/")
    markdown_path = _markdown_path_for(local_path)
    normalized_markdown_content = markdown_path.read_text(encoding="utf-8")

    return {
        "id": str(uuid.uuid4()),
        "stock_ticker": filing["ticker"],
        "central_index_key": filing["cik"],
        "company_name": filing.get("company_name"),
        "sec_filing_form": filing["form"],
        "filing_date": filing_date.isoformat() if filing_date else None,
        "report_date": report_date.isoformat() if report_date else None,
        "fiscal_year": _fiscal_year(filing_date, report_date),
        "accession_number": filing["accession_number"],
        "primary_document_file": filing["primary_document"],
        "source_document_url": filing["source_url"],
        "normalized_markdown_content": normalized_markdown_content,
        "ingested_at": ingested_at.isoformat(),
    }


async def load_source_documents() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    filings = manifest["filings"]
    ingested_at = datetime.now(UTC)

    rows = [_source_document_row(filing, ingested_at) for filing in filings]

    supabase = await get_service_role_client()
    result = (
        await supabase.table(SOURCE_DOCUMENTS_TABLE)
        .upsert(rows, on_conflict="accession_number")
        .execute()
    )

    inserted_count = len(result.data or rows)
    print(f"loaded {inserted_count} source_documents rows")
    return inserted_count


if __name__ == "__main__":
    asyncio.run(load_source_documents())
