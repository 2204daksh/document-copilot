from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Date,
    DateTime,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from models.document_chunk import DocumentChunk
    from models.document_table import DocumentTable


class SourceDocument(Base, TimestampMixin):
    __tablename__ = "source_documents"
    __table_args__ = (
        UniqueConstraint(
            "accession_number", name="uq_source_documents_accession_number"
        ),
        Index(
            "ix_source_documents_stock_ticker_fiscal_year",
            "stock_ticker",
            "fiscal_year",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    stock_ticker: Mapped[str] = mapped_column(String(16), nullable=False)
    central_index_key: Mapped[str] = mapped_column(String(10), nullable=False)
    company_name: Mapped[str | None] = mapped_column(String(255))
    sec_filing_form: Mapped[str] = mapped_column(String(16), nullable=False)
    filing_date: Mapped[date] = mapped_column(Date, nullable=False)
    report_date: Mapped[date | None] = mapped_column(Date)
    fiscal_year: Mapped[int | None] = mapped_column(Integer)
    accession_number: Mapped[str] = mapped_column(String(32), nullable=False)
    primary_document_file: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    source_document_url: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_markdown_content: Mapped[str | None] = mapped_column(Text)
    ingested_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    chunks: Mapped[list[DocumentChunk]] = relationship(
        back_populates="document"
    )
    tables: Mapped[list[DocumentTable]] = relationship(
        back_populates="document"
    )
