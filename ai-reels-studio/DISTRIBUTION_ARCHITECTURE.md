# Shyam.Decoded distribution workflow

## Source-to-target map

| Source pattern | Target |
|---|---|
| Portable DistributionVerifier streaming SHA-256 | src/distribution/vendor/verifier.py with Apache-2.0 attribution and an episode asset boundary |
| Existing platform-specific SEO and editorial approval patterns | src/distribution/seo.py and episode publication.json |
| Existing dry-run payload and receipt pattern | src/distribution/__main__.py with an offline-only command, stable identity and null receipt fields |
| Existing procedural art and typography | src/distribution/covers.py uses the editorial theme without changing production code or brand files |
| Caption, resource and analytics review | src/distribution/qa.py, resource-and-cta.json, and src/distribution/analytics.py |

## Prepare and review

1. Create a publication.json in the episode directory using Episode 2 as the structural example. Record the exact script hash, a matching candidate video, official sources with verification dates, custom topic metadata, cover concepts, verified public resource status, and approvals.
2. Run from the project root:

    python -m src.distribution --episode episodes/ep004-open-ai-tools --platforms instagram,youtube,facebook --version distribution-package-v2

3. Review the generated platform JSON, safe-area previews, two covers, guide and dry-run blockers. Regenerate in a new directory after corrections. Record approval for the exact media, caption, cover, claims, resource, connection and publication before using a separate authorized platform workflow.
4. Preserve post IDs and public URLs only from platform-confirmed outcomes. For later automation use atomic write-intent reservation, resumable container/session IDs and reconciliation before retrying an ambiguous failure.

Lifecycle contract: DRAFT → QA_READY → APPROVED → SCHEDULED → PUBLISHED → VERIFIED. This tool can produce DRAFT or QA_READY only. Later states are reserved for a separately authorized workflow with real receipts. The deterministic idempotency key is scoped to episode, platform and exact video bytes. It supports reconciliation and is not a live deduplication store. The mocked read-only retry seam handles a bounded 429 backoff and reports terminal status. Audit records do not access or include credentials.

## Official connection requirements

- Instagram Reels uses a supported Instagram professional-account publishing route. Select Instagram Login or Facebook Login, verify the corresponding content-publishing scopes and access level, then check containers and publishing eligibility. Comment/private-reply permissions and delivery testing are separate from content publishing. [Meta content publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing/)
- Facebook Reels uses a Page access token and the appropriate Page permissions, including pages_manage_posts where required by the selected route. Review upload/finish flow and actual Page role. [Meta Facebook Reels publishing](https://developers.facebook.com/docs/video-api/guides/reels-publishing/)
- YouTube uses authorized OAuth scope youtube.upload and an eligible Data API project. Confirm explicit privacy and disclosure choices and current API project restrictions separately. [YouTube upload guide](https://developers.google.com/youtube/data/guides/uploading_a_video) · [Developer policies](https://developers.google.com/youtube/terms/developer-policies/)

No account or API eligibility was tested live. Recheck official docs at execution time. Inspect chosen cover in each platform's actual crop, and confirm whether a custom thumbnail and the resource link surface are available to the account.

## Analytics

weekly(rows) accepts authorized exports with platform, posted_at, observed_at and optional metric values. It groups by platform and post age and retains null for unavailable data, including retention and links. Keep reports to a comparable observation week before grouping. Read the hook, topic, views, shares, dropoff and click observations within each cohort, and log a hypothesis for the next test. There is no analytics connector or fabricated report without input data.
