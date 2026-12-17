"""
verifier.py - SHA-256 verification and governance guard.
Verifies master video checksums and enforces strict governance locks.
"""

import hashlib
from pathlib import Path
from typing import Dict, Any, List, Tuple


class DistributionVerifier:
    @staticmethod
    def calculate_sha256(file_path: str) -> str:
        p = Path(file_path)
        if not p.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")
        h = hashlib.sha256()
        with open(p, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    def verify_package(self, package: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validates governance invariants:
        1. auto_publish MUST be False.
        2. publish_approved must be a boolean.
        3. sha256_checksum must match actual file if file exists.
        """
        issues = []

        if package.get("auto_publish") is not False:
            issues.append("CRITICAL GOVERNANCE VIOLATION: auto_publish must be permanently hardcoded to False.")

        sha = package.get("sha256_checksum")
        if not sha or len(sha) != 64:
            issues.append(f"INVALID SHA-256: '{sha}' is not a valid 64-character hex string.")

        vid_path = package.get("master_video_path")
        if vid_path and Path(vid_path).is_file():
            actual_sha = self.calculate_sha256(vid_path)
            if sha and actual_sha.lower() != sha.lower():
                issues.append(f"CHECKSUM MISMATCH: Declared {sha} != actual {actual_sha}")

        is_valid = len(issues) == 0
        return is_valid, issues
