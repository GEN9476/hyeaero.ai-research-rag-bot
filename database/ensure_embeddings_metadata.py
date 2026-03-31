"""
Apply ``ensure_embeddings_metadata.sql`` so PhlyData / RAG pipelines can use ``embeddings_metadata``.

Safe to call before ``run_embed_phlydata.py`` or ``rag_pipeline`` sync.
"""

from __future__ import annotations

import logging
from pathlib import Path

from database.postgres_client import PostgresClient
from database.split_sql import sql_statements

logger = logging.getLogger(__name__)

_MIGRATION = Path(__file__).resolve().parent / "migrations" / "ensure_embeddings_metadata.sql"


def apply_embeddings_metadata_schema(db: PostgresClient) -> bool:
    """
    Create ``embeddings_metadata`` and indexes if missing; add ``entity_type`` / ``entity_id`` when absent.
    """
    if not _MIGRATION.is_file():
        logger.error("Migration file missing: %s", _MIGRATION)
        return False
    sql_text = _MIGRATION.read_text(encoding="utf-8")
    statements = sql_statements(sql_text)
    for i, stmt in enumerate(statements, 1):
        try:
            db.execute_update(stmt)
        except Exception as e:
            msg = str(e).lower()
            if "already exists" in msg or "duplicate" in msg:
                logger.debug("Statement %s skipped (already applied): %s", i, e)
                continue
            logger.error("Migration statement %s failed: %s\n%s", i, e, stmt[:200])
            return False
    logger.info("embeddings_metadata schema ensured (%s statements)", len(statements))
    return True
