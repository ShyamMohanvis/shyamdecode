"""Safely save a completed daily research report to this brand's intelligence workbook."""
import argparse
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
from time import sleep, time
from urllib.parse import urlsplit

CONFIG = json.loads((Path(__file__).resolve().parents[1] / "brand.json").read_text(encoding="utf-8"))
BRAND = CONFIG["brand_id"]
TARGET = CONFIG["spreadsheet_id"]
HEADER = CONFIG["headers"]["Daily Research"]
SCOPE = "https://www.googleapis.com/auth/spreadsheets"
READ_RANGES = ["'Master Dashboard'!B2", "'Daily Research'!A1:J"]
TRANSIENT = {408, 429, 500, 502, 503, 504}


class DeliveryConflict(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise DeliveryConflict(message)


def validate_report(report):
    require(isinstance(report, dict), "Report must contain one JSON object")
    require(report.get("brand") == BRAND and report.get("account") == CONFIG["handle"] and
            report.get("automation_id") == CONFIG["automation_id"], "Wrong report brand, account or automation")
    run_key = report.get("run_key")
    require(isinstance(run_key, str) and re.fullmatch(BRAND + r"\|[a-zA-Z0-9][a-zA-Z0-9._|:-]{0,150}", run_key),
            "Preserve the original brand-prefixed run key")
    observed = date.fromisoformat(report["report_date_ist"]).isoformat()
    require(observed == report["report_date_ist"], "Expected an ISO date from the scheduled run")
    counts_keys = ("roster_at_run", "accounts_attempted", "accounts_with_verified_reels", "new_reel_records")
    counts = [report.get(key) for key in counts_keys]
    require(all(type(n) is int for n in counts), "All report counts must be exact integers")
    roster, attempted, verified, new = counts
    require(0 <= verified <= attempted <= roster <= 25 and 1 <= roster and 0 <= new <= 1000 and
            (new == 0 or verified > 0), "Report counts conflict")
    texts = [report.get(k) for k in ("summary", "source_run_url", "coverage_limitation")]
    require(all(isinstance(s, str) and 0 < len(s.strip()) <= 8000 for s in texts), "Summary, run link and limitations are required")
    link = urlsplit(texts[1])
    require(link.scheme == "https" and link.hostname in ("chatgpt.com", "chat.openai.com") and
            link.username is None and link.password is None and not link.query and not link.fragment,
            "Use the private ChatGPT run URL with no URL parameters")
    other = "PK" if BRAND == "SD" else "SD"
    other_handle = "@pramaankatha" if BRAND == "SD" else "@shyam.decode"
    content = " ".join(texts).lower()
    require(other.lower() + "|" not in content and other_handle not in content, "Foreign brand evidence in report")
    return [run_key, observed, *counts, *texts, "Saved"]


def read_state(api):
    data = api.values().batchGet(spreadsheetId=TARGET, ranges=READ_RANGES,
                                valueRenderOption="UNFORMATTED_VALUE").execute()
    require(data.get("spreadsheetId") == TARGET, "Wrong intelligence workbook")
    ranges = data.get("valueRanges", [])
    require(len(ranges) == 2 and ranges[0].get("values") == [[BRAND]], "Wrong workbook Brand ID")
    rows = ranges[1].get("values", [])
    require(rows and rows[0] == HEADER, "Daily Research header mismatch")
    return rows


def canonical_date(value):
    # Older manual imports may be genuine Sheet dates rather than literal strings.
    if type(value) in (int, float) and 1 <= value <= 2958465:
        return (date(1899, 12, 30) + timedelta(days=int(value))).isoformat()
    return value


def find_existing(rows, expected):
    matches = [(pos, row) for pos, row in enumerate(rows[1:], start=2) if row and row[0] == expected[0]]
    require(len(matches) <= 1, "Duplicate run key already exists")
    if matches:
        pos, row = matches[0]
        require(row == expected, "Existing run key contains different report data")
        return pos
    require(not any(len(row) > 1 and row[0] and canonical_date(row[1]) == expected[1] for row in rows[1:]),
            "Another report already uses this brand and date. Review without overwriting.")
    return None


def sheet_id(api):
    meta = api.get(spreadsheetId=TARGET, fields="spreadsheetId,sheets(properties(sheetId,title))").execute()
    require(meta.get("spreadsheetId") == TARGET, "Wrong workbook metadata")
    ids = [sheet["properties"]["sheetId"] for sheet in meta.get("sheets", [])
           if sheet["properties"]["title"] == "Daily Research"]
    require(len(ids) == 1 and type(ids[0]) is int, "Expected one Daily Research tab")
    return ids[0]


def cell_value(value):
    return {"userEnteredValue": {"numberValue" if type(value) is int else "stringValue": value}}


def write_batch(expected, tab_id):
    key = expected[0]
    digest = hashlib.sha256(f"{TARGET}/{BRAND}/daily/{expected[1]}".encode()).digest()
    marker = int.from_bytes(digest[:4], "big") % 2147483647 + 1
    return {"requests": [
        {"createDeveloperMetadata": {"developerMetadata": {
            "metadataId": marker, "metadataKey": f"{BRAND}_verified_research_delivery",
            "metadataValue": key, "location": {"sheetId": tab_id}, "visibility": "DOCUMENT",
        }}},
        {"appendCells": {"sheetId": tab_id, "rows": [{"values": [cell_value(value) for value in expected]}],
                         "fields": "userEnteredValue"}},
    ]}


def status_code(error):
    return getattr(getattr(error, "resp", None), "status", None)


def retryable(error):
    return status_code(error) in TRANSIENT or isinstance(error, (TimeoutError, ConnectionError, OSError))


def delivery_receipt(row, position):
    exported=json.dumps(row,ensure_ascii=False,separators=(",", ":")).encode("utf-8")
    return {
        "receipt_version": 2,
        "status": "SAVED_AND_VERIFIED",
        "brand": BRAND,
        "run_key": row[0],
        "report_date_ist": row[1],
        "accounts_attempted": row[3],
        "accounts_with_verified_reels": row[4],
        "new_reel_records_reported": row[5],
        "source_references": [row[7]],
        "export_record_keys": [row[0]],
        "export_row_sha256": hashlib.sha256(exported).hexdigest(),
        "range": f"Daily Research!A{position}:J{position}",
        "readback": "exact_row_verified",
        "competitor_evidence": "none_reported" if row[4]==0 else "reported_in_summary",
    }


def persist(api, report, wait=sleep):
    row = validate_report(report)
    error = None
    for attempt in range(3):
        try:
            prior = find_existing(read_state(api), row)
            if prior is not None:
                return delivery_receipt(row, prior)
            tab_id = sheet_id(api)
            try:
                api.batchUpdate(spreadsheetId=TARGET, body=write_batch(row, tab_id)).execute()
            except Exception as write_error:
                # A timeout or a duplicate metadata ID may follow an already committed batch.
                if status_code(write_error) not in (400, 409) and not retryable(write_error):
                    raise
                error = write_error
            else:
                error = None
            saved = find_existing(read_state(api), row)
            if saved is not None:
                return delivery_receipt(row, saved)
            if error and not retryable(error):
                raise DeliveryConflict("Google rejected the batch and the exact report row was absent on readback")
        except DeliveryConflict:
            raise
        except Exception as request_error:
            if not retryable(request_error):
                raise DeliveryConflict(f"Google delivery request failed (HTTP {status_code(request_error) or 'unknown'})") from None
            error = request_error
        if attempt < 2:
            wait(2 ** attempt)
    raise DeliveryConflict("Exact readback unavailable after three attempts; commit may be pending. Retry the same report key.")


def connect(credential_file):
    from google.oauth2.service_account import Credentials
    from googleapiclient.discovery import build

    info = json.loads(credential_file.read_text(encoding="utf-8-sig"))
    require(info.get("type") == "service_account" and info.get("token_uri") == "https://oauth2.googleapis.com/token" and
            info.get("universe_domain", "googleapis.com") == "googleapis.com", "Expected a dedicated Google service account")
    require(not info.get("client_email", "").endswith("@developer.gserviceaccount.com"),
            "Use a dedicated file-scoped writer identity")
    credentials = Credentials.from_service_account_info(info, scopes=[SCOPE])
    return build("sheets", "v4", credentials=credentials, cache_discovery=False).spreadsheets()



class DeliveryQueue:
    """Persist pending payloads and receipts in the brand's existing workspace ledger."""
    def __init__(self, path):
        if path.is_symlink() or path.parent.is_symlink():
            raise DeliveryConflict("Unsafe delivery ledger path")
        self.db = sqlite3.connect(path, timeout=5)
        self.db.execute("""CREATE TABLE IF NOT EXISTS report_delivery_outbox (
            day TEXT PRIMARY KEY, payload TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
            retry_at INTEGER NOT NULL DEFAULT 0, receipt TEXT
        )""")

    def enqueue(self, report):
        row = validate_report(report)
        payload = json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO report_delivery_outbox(day,payload) VALUES (?,?)", (row[1], payload))
            old = self.db.execute("SELECT payload FROM report_delivery_outbox WHERE day=?", (row[1],)).fetchone()[0]
            require(old == payload, "A different immutable report is already queued for this date")
        return row[1]

    def due(self, now=None):
        now = int(time()) if now is None else now
        return self.db.execute("""SELECT day FROM report_delivery_outbox
             WHERE receipt IS NULL AND retry_at<=? ORDER BY retry_at,day LIMIT 10""", (now,)).fetchall()

    def deliver(self, api, day, save=persist, now=None):
        now = int(time()) if now is None else now
        queued = self.db.execute("SELECT payload, receipt FROM report_delivery_outbox WHERE day=?", (day,)).fetchone()
        require(queued is not None, "No exact report is queued for this date")
        payload, _ = queued
        try:
            receipt = save(api, json.loads(payload))
        except DeliveryConflict:
            with self.db:
                self.db.execute("""UPDATE report_delivery_outbox SET attempts=attempts+1,
                        retry_at=?+MIN(21600, 300*(1<<MIN(attempts, 7)))
                        WHERE day=? AND receipt IS NULL""", (now, day))
            raise
        with self.db:
            self.db.execute("UPDATE report_delivery_outbox SET receipt=?, retry_at=0 WHERE day=?",
                            (json.dumps(receipt, sort_keys=True), day))
        return receipt


def existing_ledger():
    root = Path(__file__).resolve().parents[4]
    ledger = root / f".{BRAND.lower()}-workflow" / "jobs.sqlite3"
    require(ledger.is_file() and ledger.resolve().parent.parent == root, "Existing brand workspace ledger required")
    return ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, nargs="?")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--validate-only", action="store_true")
    mode.add_argument("--enqueue-only", action="store_true", help="Save an exact report for a later authorized retry")
    mode.add_argument("--credential-file", type=Path, help="Existing dedicated Google service account credential")
    args = parser.parse_args()
    if args.report is None and args.credential_file is None:
        parser.error("A report is required for validation or enqueue")
    queue = None
    try:
        report = json.loads(args.report.read_text(encoding="utf-8-sig")) if args.report else None
        if args.validate_only:
            row = validate_report(report)
            print(json.dumps({"status": "VALIDATED_NOT_SAVED", "brand": BRAND, "run_key": row[0]}))
        else:
            queue = DeliveryQueue(existing_ledger())
            day = queue.enqueue(report) if report is not None else None
            if args.enqueue_only:
                print(json.dumps({"status": "QUEUED_NOT_SAVED", "brand": BRAND, "day": day}))
            else:
                api = connect(args.credential_file)
                if day:
                    print(json.dumps(queue.deliver(api, day)))
                else:
                    failures = 0
                    for pending, in queue.due():
                        try:
                            print(json.dumps(queue.deliver(api, pending)))
                        except DeliveryConflict as error:
                            failures += 1
                            print(json.dumps({"status":"NOT_SAVED","brand":BRAND,"day":pending,
                                              "reason":str(error)}),file=sys.stderr)
                    if failures:
                        return 1
    except (ValueError, KeyError, TypeError, OSError, ImportError, sqlite3.Error) as error:
        # Do not log OAuth values, request bodies or upstream messages.
        reason = str(error) if isinstance(error, DeliveryConflict) else type(error).__name__
        print(json.dumps({"status": "NOT_SAVED", "brand": BRAND, "reason": reason}), file=sys.stderr)
        return 1
    finally:
        if queue:
            queue.db.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
