"""
Instagram Follow-to-Unlock DM Automation Server
Brand: Shyam Decode (@shyam.decode)

Strictly enforces:
1. Meta webhook signature verification (HMAC-SHA256).
2. Step A: Detects comments on EP007 (HISTORY) and EP005 (GLM).
3. Step B: Sends opening DM via Private Reply (WITHOUT gated links).
4. Step C: Waits for user DM interaction (standard 24h messaging window).
5. Step D: Verifies follow status via User Profile API (is_user_follow_business).
6. Step E: Delivers gated resource kit ONLY if follow status is verified true.
7. Step F: Guides non-followers to follow and recheck via "CHECK".
8. Step G: Safely handles unknown/error states without link leakage.
9. Persistent SQLite state and complete idempotency.
"""

import os
import sys
import logging
from flask import Flask, request, jsonify

# Local modules
from security import verify_signature, mask_token
from database import AutomationDatabase
from resources import (
    match_keyword_to_resource,
    get_opening_dm_message,
    get_public_comment_reply,
    get_unlocked_resource_message,
    get_non_follower_message,
    get_still_not_following_message,
    get_unknown_status_message,
    RESOURCES
)
from meta_client import MetaGraphClient, FollowerStatus

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("automation.server")


def create_app(test_config: dict | None = None) -> Flask:
    """Application factory for Flask webhook server."""
    app = Flask(__name__)

    # Load configuration
    page_access_token = os.getenv("META_PAGE_ACCESS_TOKEN", "")
    verify_token = os.getenv("META_VERIFY_TOKEN", "shyam_decode_secret_verify_token")
    app_secret = os.getenv("META_APP_SECRET", "")
    api_version = os.getenv("GRAPH_API_VERSION", "v21.0")
    db_path = os.getenv("SQLITE_DB_PATH", os.path.join(os.path.dirname(__file__), "automation_store.db"))
    resource_pdf_url = os.getenv("RESOURCE_PDF_URL", "")
    enable_public_replies = os.getenv("ENABLE_PUBLIC_COMMENT_REPLIES", "true").lower() in ("true", "1", "yes")

    if test_config:
        page_access_token = test_config.get("META_PAGE_ACCESS_TOKEN", page_access_token)
        verify_token = test_config.get("META_VERIFY_TOKEN", verify_token)
        app_secret = test_config.get("META_APP_SECRET", app_secret)
        api_version = test_config.get("GRAPH_API_VERSION", api_version)
        db_path = test_config.get("SQLITE_DB_PATH", db_path)
        resource_pdf_url = test_config.get("RESOURCE_PDF_URL", resource_pdf_url)
        enable_public_replies = test_config.get("ENABLE_PUBLIC_COMMENT_REPLIES", enable_public_replies)

    # Initialize components
    db = test_config.get("db") if test_config and "db" in test_config else AutomationDatabase(db_path)
    meta_client = test_config.get("meta_client") if test_config and "meta_client" in test_config else MetaGraphClient(
        access_token=page_access_token,
        api_version=api_version
    )

    app.config.update({
        "DB": db,
        "META_CLIENT": meta_client,
        "VERIFY_TOKEN": verify_token,
        "APP_SECRET": app_secret,
        "RESOURCE_PDF_URL": resource_pdf_url,
        "ENABLE_PUBLIC_REPLIES": enable_public_replies
    })

    logger.info(f"Initialized server with Graph API {api_version}, token: {mask_token(page_access_token)}")

    @app.route("/health", methods=["GET"])
    def health():
        """Health check endpoint."""
        return jsonify({
            "status": "ok",
            "service": "instagram_follow_automation",
            "database": "connected",
            "version": "2.0.0"
        }), 200

    @app.route("/webhook", methods=["GET"])
    def webhook_verify():
        """Meta Webhook Verification endpoint."""
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode == "subscribe" and token == app.config["VERIFY_TOKEN"]:
            logger.info("Webhook verification challenge passed successfully.")
            return challenge, 200
        else:
            logger.warning(f"Webhook verification failed. Token mismatch or missing mode.")
            return "Forbidden", 403

    @app.route("/webhook", methods=["POST"])
    def webhook_event():
        """Handle incoming Meta webhooks (Instagram comments and messages)."""
        # 1. Signature Verification
        raw_body = request.get_data()
        signature_header = request.headers.get("X-Hub-Signature-256")
        if not verify_signature(raw_body, signature_header, app.config["APP_SECRET"]):
            logger.error("Invalid webhook signature rejected (403).")
            return jsonify({"error": "Invalid signature"}), 403

        data = request.get_json(silent=True)
        if not data or data.get("object") != "instagram":
            return jsonify({"status": "ignored"}), 200

        for entry in data.get("entry", []):
            # --- Branch 1: Comments under changes[] ---
            for change in entry.get("changes", []):
                if change.get("field") == "comments":
                    handle_comment_event(change.get("value", {}), app.config)

            # --- Branch 2: Direct Messages under messaging[] ---
            for msg_item in entry.get("messaging", []):
                handle_messaging_event(msg_item, app.config)

        return jsonify({"status": "processed"}), 200

    return app


def handle_comment_event(value: dict, config: dict):
    """
    Process incoming Instagram comment event.
    Step A: Detect comment & keyword.
    Step B: Send opening DM via Private Reply (NO GATED LINKS).
    """
    db: AutomationDatabase = config["DB"]
    meta_client: MetaGraphClient = config["META_CLIENT"]
    enable_public: bool = config["ENABLE_PUBLIC_REPLIES"]

    comment_id = value.get("id")
    text = value.get("text", "").strip()
    from_user = value.get("from", {}).get("username", "user")
    media_id = value.get("media", {}).get("id")

    if not comment_id:
        return

    # Idempotency check: prevent duplicate comment processing
    event_key = f"comment:{comment_id}"
    if db.is_event_processed(event_key):
        logger.info(f"[IDEMPOTENT] Comment {comment_id} already processed. Skipping duplicate.")
        return

    # Match keyword
    resource_id = match_keyword_to_resource(text)
    if not resource_id:
        logger.info(f"Comment {comment_id} by @{from_user} ('{text}') did not match any trigger keyword.")
        return

    logger.info(f"[STEP A] Matched keyword in comment {comment_id} by @{from_user} -> Resource {resource_id}")

    # Mark processed and store pending request
    db.mark_event_processed(event_key, "comment")
    db.create_or_update_request(
        comment_id=comment_id,
        media_id=media_id,
        username=from_user,
        keyword=text,
        resource_id=resource_id,
        status="PENDING_INTERACTION"
    )

    # Step B: Send opening DM via Private Reply (strictly NO gated links)
    opening_dm = get_opening_dm_message(resource_id)
    dm_res = meta_client.send_private_reply(comment_id, opening_dm)

    if dm_res.get("success"):
        logger.info(f"[STEP B] Opening DM sent for comment {comment_id}")
        db.update_request_status(comment_id, "WAITING_INTERACTION")
    else:
        logger.error(f"[STEP B FAILED] Could not send private reply: {dm_res.get('error')}")
        db.update_request_status(comment_id, "FAILED_PRIVATE_REPLY")

    # Optional public comment reply
    if enable_public:
        public_reply = get_public_comment_reply(resource_id)
        meta_client.post_comment_reply(comment_id, public_reply)


def handle_messaging_event(msg_item: dict, config: dict):
    """
    Process incoming direct message from user.
    Step C: Establish interaction consent and extract IGSID.
    Step D: Verify follower status (is_user_follow_business).
    Step E / F / G: Route to follower, non-follower, or unknown status.
    """
    db: AutomationDatabase = config["DB"]
    meta_client: MetaGraphClient = config["META_CLIENT"]
    pdf_url: str = config["RESOURCE_PDF_URL"]

    # Filter out echoes (messages sent by the page)
    if msg_item.get("message", {}).get("is_echo"):
        return

    igsid = msg_item.get("sender", {}).get("id")
    mid = msg_item.get("message", {}).get("mid")
    text = msg_item.get("message", {}).get("text", "").strip()

    if not igsid or not text:
        return

    # Idempotency check: prevent duplicate message processing
    event_key = f"mid:{mid}"
    if mid and db.is_event_processed(event_key):
        logger.info(f"[IDEMPOTENT] Message {mid} already processed. Skipping duplicate.")
        return

    if mid:
        db.mark_event_processed(event_key, "message")

    logger.info(f"[STEP C] User interaction received from IGSID {igsid}: '{text}'")

    # Determine requested resource
    target_resource = match_keyword_to_resource(text)
    is_check_intent = text.upper() == "CHECK"

    if not target_resource:
        # Check if user has an active pending request in database
        pending_req = db.get_pending_request_for_user(igsid=igsid)
        if pending_req:
            target_resource = pending_req["resource_id"]
        else:
            user_record = db.get_user(igsid)
            if user_record and user_record.get("active_resource_id"):
                target_resource = user_record["active_resource_id"]

    if not target_resource:
        # User messaged without prior comment or known keyword
        logger.info(f"No pending resource found for IGSID {igsid}. Sending guidance prompt.")
        meta_client.send_direct_message(
            igsid,
            "Hey! 👋 Welcome to Shyam Decode. Which free setup kit would you like to unlock?\n\n"
            "Reply HISTORY for the AI History Documentary kit 🎬\n"
            "Reply GLM for the GLM 5.2 300M tokens guide ⚡"
        )
        return

    # Associate IGSID with the pending request and user record
    db.upsert_user(igsid=igsid, active_resource_id=target_resource)
    pending_req = db.get_pending_request_for_user(igsid=igsid)
    if pending_req:
        db.update_request_status(pending_req["comment_id"], "VERIFYING_FOLLOW", igsid=igsid)

    # Step D: Verify follow status via Meta User Profile API
    profile_data = meta_client.get_user_profile(igsid)
    follow_status = profile_data.get("status")
    username = profile_data.get("username")
    if username:
        db.upsert_user(igsid=igsid, username=username)

    logger.info(f"[STEP D] Follow verification for IGSID {igsid} returned status: {follow_status}")

    # --- Step E: Follower Branch (is_user_follow_business == True) ---
    if follow_status == FollowerStatus.FOLLOWER:
        db.upsert_user(igsid=igsid, is_follower=True)

        # Check if already delivered
        if db.is_resource_delivered(igsid, target_resource):
            logger.info(f"Resource {target_resource} was already delivered to IGSID {igsid}.")
            meta_client.send_direct_message(
                igsid,
                "You're already verified as a Shyam Decode follower! 🌟\n\n"
                "Here are your unlocked links again:\n\n" +
                get_unlocked_resource_message(target_resource, pdf_url)
            )
        else:
            logger.info(f"[STEP E] Delivering unlocked resource {target_resource} to follower IGSID {igsid}")
            unlocked_msg = get_unlocked_resource_message(target_resource, pdf_url)
            send_res = meta_client.send_direct_message(igsid, unlocked_msg)
            if send_res.get("success"):
                db.record_delivery(igsid, target_resource, send_res.get("message_id"))
                if pending_req:
                    db.update_request_status(pending_req["comment_id"], "VERIFIED_UNLOCKED", igsid=igsid)

    # --- Step F: Non-Follower Branch (is_user_follow_business == False) ---
    elif follow_status == FollowerStatus.NON_FOLLOWER:
        logger.info(f"[STEP F] User IGSID {igsid} is verified as NOT following. Sending follow gate.")
        db.upsert_user(igsid=igsid, is_follower=False)
        if pending_req:
            db.update_request_status(pending_req["comment_id"], "PENDING_FOLLOW", igsid=igsid)

        if is_check_intent:
            meta_client.send_direct_message(igsid, get_still_not_following_message())
        else:
            meta_client.send_direct_message(igsid, get_non_follower_message())

    # --- Step G: Unknown / Inconclusive Branch ---
    else:
        logger.warning(f"[STEP G] Follow status unknown for IGSID {igsid} (error: {profile_data.get('error')})")
        if pending_req:
            db.update_request_status(pending_req["comment_id"], "UNKNOWN_STATUS", igsid=igsid)

        # Non-negotiable: Never send gated links when status is unknown!
        meta_client.send_direct_message(igsid, get_unknown_status_message())


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app = create_app()
    logger.info(f"Starting Instagram Follow-to-Unlock Automation server on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=False)
