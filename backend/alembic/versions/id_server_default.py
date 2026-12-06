from collections.abc import Sequence

from alembic import op

revision: str = "id_server_default"
down_revision: str | Sequence[str] | None = "cf4dc56eaf5e"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLES = [
    "users",
    "chat_threads",
    "chat_messages",
    "message_citations",
    "source_documents",
    "document_chunks",
    "document_tables",
]


def upgrade() -> None:
    for table_name in TABLES:
        op.execute(
            f'ALTER TABLE public."{table_name}" '
            "ALTER COLUMN id SET DEFAULT gen_random_uuid();"
        )


def downgrade() -> None:
    for table_name in TABLES:
        op.execute(
            f'ALTER TABLE public."{table_name}" ALTER COLUMN id DROP DEFAULT;'
        )
