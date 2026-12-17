from copy import deepcopy
from datetime import date
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import persist_research as delivery


class RequestError(Exception):
    def __init__(self, status):
        self.resp = SimpleNamespace(status=status)


class Workbook:
    def __init__(self):
        self.brand = delivery.BRAND
        self.rows = [delivery.HEADER.copy()]
        self.marker_ids = set()
        self.calls = 0
        self.failures = []
        self.tamper_readback = False

    def values(self):
        return self

    def batchGet(self, **request):
        assert request["spreadsheetId"] == delivery.TARGET and request["ranges"] == delivery.READ_RANGES
        body = {"spreadsheetId": delivery.TARGET, "valueRanges": [
            {"values": [[self.brand]]}, {"values": deepcopy(self.rows)},
        ]}
        if self.tamper_readback and len(self.rows)>1:
            body["valueRanges"][1]["values"][-1][6] = "Unexpected value"
        return SimpleNamespace(execute=lambda: body)

    def get(self, **request):
        assert request["spreadsheetId"] == delivery.TARGET
        result = {"spreadsheetId": delivery.TARGET, "sheets": [{"properties":{"sheetId":102,"title":"Daily Research"}}]}
        return SimpleNamespace(execute=lambda: result)

    def batchUpdate(self, **request):
        assert request["spreadsheetId"] == delivery.TARGET and len(request["body"]["requests"]) == 2
        marker, append = request["body"]["requests"]
        marker = marker["createDeveloperMetadata"]["developerMetadata"]["metadataId"]
        append = append["appendCells"]
        assert append["sheetId"] == 102 and append["fields"] == "userEnteredValue"
        cells = append["rows"][0]["values"]
        row = [next(iter(cell["userEnteredValue"].values())) for cell in cells]

        def execute():
            self.calls += 1
            failure = self.failures.pop(0) if self.failures else None
            if failure in (403, 429, 503):
                raise RequestError(failure)
            if marker in self.marker_ids:
                raise RequestError(400)
            self.marker_ids.add(marker)
            self.rows.append(row)
            if failure == "timeout-after-commit":
                raise TimeoutError()
            if failure == "other-commit":
                raise RequestError(400)
            return {}
        return SimpleNamespace(execute=execute)


def fixture():
    return {
        "brand": delivery.BRAND, "account": delivery.CONFIG["handle"],
        "automation_id": delivery.CONFIG["automation_id"], "report_date_ist": "2026-11-30",
        "run_key": delivery.BRAND + "|fixture-2026-11-30",
        "roster_at_run": 25, "accounts_attempted": 8, "accounts_with_verified_reels": 1, "new_reel_records": 2,
        "summary": "=This must be a literal user-entered string", "source_run_url": "https://chatgpt.com/c/fixture",
        "coverage_limitation": "Limited capture in this synthetic delivery fixture",
    }


class ReportDelivery(unittest.TestCase):
    def test_duplicate_replay_keeps_one_row(self):
        workbook = Workbook()
        first = delivery.persist(workbook, fixture(), wait=lambda _: None)
        second = delivery.persist(workbook, fixture(), wait=lambda _: None)
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "SAVED_AND_VERIFIED")
        self.assertEqual(first["run_key"], fixture()["run_key"])
        self.assertEqual(first["range"], "Daily Research!A2:J2")
        self.assertEqual(workbook.calls, 1)
        self.assertEqual(len(workbook.rows), 2)
        self.assertTrue(workbook.rows[1][6].startswith("="))
        cell = delivery.cell_value("=literal")
        self.assertEqual(cell["userEnteredValue"], {"stringValue": "=literal"})

    def test_timeout_and_racing_save_use_readback(self):
        for after_commit in ("timeout-after-commit", "other-commit"):
            with self.subTest(after_commit=after_commit):
                workbook = Workbook()
                workbook.failures = [after_commit]
                result = delivery.persist(workbook, fixture(), wait=lambda _: None)
                self.assertEqual(result["status"], "SAVED_AND_VERIFIED")
                self.assertEqual(workbook.calls, 1)
                self.assertEqual(len(workbook.rows), 2)

    def test_transient_retry_and_permission_stop(self):
        workbook = Workbook()
        workbook.failures = [429, 503]
        sleeps = []
        delivery.persist(workbook, fixture(), wait=sleeps.append)
        self.assertEqual(sleeps, [1, 2])
        workbook = Workbook()
        workbook.failures = [403]
        with self.assertRaisesRegex(delivery.DeliveryConflict, "HTTP 403"):
            delivery.persist(workbook, fixture(), wait=self.fail)
        self.assertEqual(workbook.calls, 1)
        self.assertEqual(len(workbook.rows), 1)

    def test_wrong_brand_conflict_and_tampering(self):
        workbook = Workbook()
        workbook.brand = "FOREIGN"
        with self.assertRaisesRegex(delivery.DeliveryConflict, "Brand ID"):
            delivery.persist(workbook, fixture(), wait=self.fail)
        self.assertEqual(workbook.calls, 0)
        workbook = Workbook()
        workbook.rows.append([delivery.BRAND+"|historic", (date(2026,11,30)-date(1899,12,30)).days])
        with self.assertRaisesRegex(delivery.DeliveryConflict, "already uses"):
            delivery.persist(workbook, fixture(), wait=self.fail)
        self.assertEqual(workbook.calls, 0)
        workbook = Workbook()
        workbook.tamper_readback = True
        with self.assertRaisesRegex(delivery.DeliveryConflict, "different report"):
            delivery.persist(workbook, fixture(), wait=self.fail)
        self.assertEqual(workbook.calls, 1)

    def test_report_isolation_and_transient_limit(self):
        report = fixture()
        report["account"] = "@foreign"
        with self.assertRaisesRegex(delivery.DeliveryConflict, "Wrong report"):
            delivery.validate_report(report)
        workbook = Workbook()
        workbook.failures = [503, 503, 503]
        with self.assertRaisesRegex(delivery.DeliveryConflict, "after three"):
            delivery.persist(workbook, fixture(), wait=lambda _: None)
        self.assertEqual(workbook.calls, 3)
        self.assertEqual(len(workbook.rows), 1)


    def test_persistent_retry_restarts_with_same_payload(self):
        with TemporaryDirectory() as scratch:
            path = Path(scratch) / "ledger.sqlite3"
            queue = delivery.DeliveryQueue(path)
            payload = fixture()
            day = queue.enqueue(payload)
            changed = {**payload, "summary":"A different report"}
            with self.assertRaisesRegex(delivery.DeliveryConflict, "different immutable"):
                queue.enqueue(changed)
            failure = Workbook()
            failure.failures = [503, 503, 503]
            save = lambda api, report: delivery.persist(api, report, wait=lambda _: None)
            with self.assertRaises(delivery.DeliveryConflict):
                queue.deliver(failure, day, save=save, now=1000)
            queue.db.close()

            reopened = delivery.DeliveryQueue(path)
            self.assertEqual(reopened.due(now=1299), [])
            self.assertEqual(reopened.due(now=1300), [(day,)])
            workbook = Workbook()
            result = reopened.deliver(workbook, day, save=save, now=1300)
            self.assertEqual(result["run_key"], payload["run_key"])
            self.assertEqual(result["status"], "SAVED_AND_VERIFIED")
            self.assertEqual(reopened.due(now=1301), [])
            self.assertEqual(len(workbook.rows), 2)
            reopened.db.close()
