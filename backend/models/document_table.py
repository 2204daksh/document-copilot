from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy import text as sql_text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from models.source_document import SourceDocument


class DocumentTable(Base, TimestampMixin):
    __tablename__ = "document_tables"
    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "table_index",
            name="uq_document_tables_document_table",
        ),
        Index("ix_document_tables_document_id", "document_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("source_documents.id"),
        nullable=False,
    )
    table_index: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str | None] = mapped_column(Text)
    reporting_units: Mapped[str | None] = mapped_column(String(255))
    markdown_content: Mapped[str] = mapped_column(Text, nullable=False)
    table_data_json: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        server_default=sql_text("'{}'::jsonb"),
    )
    source_html_document_hash: Mapped[str] = mapped_column(
        String(64), nullable=False
    )

    document: Mapped[SourceDocument] = relationship(back_populates="tables")
