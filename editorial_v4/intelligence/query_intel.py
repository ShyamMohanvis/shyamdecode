"""Query the Editorial Motion V4 SQLite FTS5 Motion Intelligence Library.

Retrieves the top 3-5 code-only compatible techniques for any scene brief,
preserving source attribution and license notes.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(os.environ.get("SHYAM_MOTION_INTEL_DB", Path(__file__).resolve().parent / "motion_intel.sqlite"))


def _fts_query_from_text(text: str) -> str:
    tokens = [t.lower() for t in re.findall(r"[A-Za-z0-9_]{2,}", text or "")]
    stop = {"the", "and", "for", "with", "into", "from", "this", "that", "your", "our", "are", "show", "scene"}
    uniq: list[str] = []
    for t in tokens:
        if t not in stop and t not in uniq:
            uniq.append(t)
    if not uniq:
        return "kinetic OR ui OR workflow"
    return " OR ".join(f'"{t}"' for t in uniq[:12])


def retrieve_scene_techniques(
    query: str,
    domain: str | None = None,
    code_only: bool = True,
    status: str | None = None,
    limit: int = 4,
    db_path: Path = DB_PATH,
) -> list[dict[str, Any]]:
    limit = max(1, min(int(limit), 8))
    if not db_path.exists():
        raise FileNotFoundError(f"Motion intelligence DB missing: {db_path}")

    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    fts_expr = _fts_query_from_text(query)

    clauses = ["techniques_fts MATCH ?"]
    params: list[Any] = [fts_expr]
    if code_only:
        clauses.append("t.code_only_compatible = 1")
        clauses.append("t.is_incomplete = 0")
    if domain:
        clauses.append("(t.primary_domain = ? OR t.secondary_domains_json LIKE ?)")
        params.extend([domain, f'%"{domain}"%'])
    if status:
        clauses.append("t.implementation_status = ?")
        params.append(status)

    sql = f"""
    SELECT
        t.id, t.title, t.primary_domain, t.secondary_domains_json, t.tech_tags_json,
        t.principles, t.implementation_recipe, t.attribution_author, t.source_repo,
        t.source_url, t.license_note, COALESCE(t.implementation_status, 'experimental') AS implementation_status,
        bm25(techniques_fts) AS rank
    FROM techniques_fts
    JOIN techniques t ON t.id = techniques_fts.id
    WHERE {' AND '.join(clauses)}
    ORDER BY rank
    LIMIT ?
    """
    params.append(limit * 3)
    rows = con.execute(sql, params).fetchall()

    # Fallback relaxed search if narrow query matches fewer than 3 entries
    if len(rows) < limit and domain:
        rows = con.execute(
            """
            SELECT
                id, title, primary_domain, secondary_domains_json, tech_tags_json,
                principles, implementation_recipe, attribution_author, source_repo,
                source_url, license_note, 0.0 AS rank
            FROM techniques
            WHERE code_only_compatible = 1 AND is_incomplete = 0 AND primary_domain = ?
            LIMIT ?
            """,
            (domain, limit),
        ).fetchall()

    con.close()

    # Deduplicate similar principle strings / repos to ensure diverse top techniques
    out: list[dict[str, Any]] = []
    seen_titles: set[str] = set()
    for row in rows:
        key = row["title"].split(":")[0].strip().lower()
        if key in seen_titles:
            continue
        seen_titles.add(key)
        out.append({
            "id": row["id"],
            "title": row["title"],
            "primary_domain": row["primary_domain"],
            "secondary_domains": json.loads(row["secondary_domains_json"]),
            "tech_tags": json.loads(row["tech_tags_json"]),
            "principles": row["principles"],
            "implementation_recipe": row["implementation_recipe"],
            "attribution_author": row["attribution_author"],
            "source_repo": row["source_repo"],
            "source_url": row["source_url"],
            "license_note": row["license_note"],
            "implementation_status": row["implementation_status"] if "implementation_status" in row.keys() else "experimental",
        })
        if len(out) >= limit:
            break
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Query Editorial Motion V4 intelligence DB")
    parser.add_argument("query", help="Scene topic, description, or keywords")
    parser.add_argument("--domain", default=None, help="Optional filter domain")
    parser.add_argument("--limit", type=int, default=4, help="Techniques to return (3-5 recommended)")
    parser.add_argument("--status", choices=["implemented", "verified", "experimental", "reference-only"], default=None)
    parser.add_argument("--include-external", action="store_true", help="Include entries needing external assets")
    args = parser.parse_args()

    res = retrieve_scene_techniques(
        args.query,
        domain=args.domain,
        code_only=not args.include_external,
        status=args.status,
        limit=args.limit,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
