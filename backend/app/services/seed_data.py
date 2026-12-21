"""Authentic Japan-India IT engineering seed dataset for DevBridge AI."""

SEED_GLOSSARY = [
    ("仕様", "しよう (shiyou)", "specification", "Product", "Refers to formal product/functional requirements document."),
    ("工数", "こうすう (kousuu)", "engineering effort", "Project", "Person-days or story-point effort estimate."),
    ("改修", "かいしゅう (kaishuu)", "enhancement", "Engineering", "Modification or refactoring of an existing feature."),
    ("不具合", "ふぐあい (fuguai)", "defect", "QA", "Production or staging bug/malfunction."),
    ("障害", "しょうがい (shougai)", "outage", "SRE", "Severe production incident or service disruption."),
    ("切り戻し", "きりもどし (kirimodoshi)", "rollback", "DevOps", "Reverting a release back to the previous stable version."),
    ("検証環境", "けんしょうかんきょう (kenshou kankyou)", "staging environment", "DevOps", "Pre-production QA/verification environment."),
    ("本番環境", "ほんばんかんきょう (honban kankyou)", "production environment", "DevOps", "Live customer-facing environment."),
    ("再発防止", "さいはつぼうし (saihatsu boushi)", "preventive action", "SRE", "Post-mortem corrective measures to prevent recurrence."),
    ("権限", "けんげん (kengen)", "authorization", "Security", "Role-based access control / permissions."),
    ("認証", "にんしょう (ninshou)", "authentication", "Security", "User login / OAuth / token identity check."),
    ("決済", "けっさい (kessai)", "payment settlement", "FinTech", "Checkout, charge, or billing transaction processing."),
    ("排他制御", "はいたせいぎょ (haita seigyo)", "concurrency lock", "Backend", "Preventing race conditions during simultaneous writes."),
    ("リトライ", "ritorai", "retry logic", "Backend", "Exponential backoff or retry mechanism for transient failures."),
    ("タイムアウト", "taimuauto", "timeout", "Backend", "Maximum wait threshold for network or DB calls."),
    ("ログ出力", "ろぐしゅつりょく (rogu shutsuryoku)", "audit logging", "Observability", "Structured logging for traceability and debugging."),
    ("性能劣化", "せいのうれっか (seinou rekka)", "performance degradation", "SRE", "Increase in latency or drop in throughput."),
    ("納期", "のうき (nouki)", "delivery deadline", "Project", "Committed release or client milestone date."),
    ("影響範囲", "えいきょうはんい (eikyou hani)", "blast radius", "Engineering", "Modules, APIs, and users impacted by a change."),
    ("二重送信", "にじゅうそうしん (nijuu soushin)", "duplicate submission", "FinTech", "Idempotency risk where the same request runs twice."),
    ("暗号化", "あんごうか (angouka)", "encryption", "Security", "Protecting sensitive PII or tokens at rest/in transit."),
    ("監視", "かんし (kanshi)", "monitoring", "Observability", "Metrics, alerts, and health check tracking."),
    ("キャッシュ", "kyasshu", "cache", "Backend", "Redis or in-memory caching layer."),
    ("API連携", "API れんけい (renkei)", "API integration", "Backend", "Cross-service contract or external API connection."),
]

SEED_TICKETS = [
    {
        "ticket_key": "DB-101",
        "title": "Checkout double-charge prevention on slow 4G networks",
        "raw_text": (
            "決済画面で二重送信が発生する可能性があるため、少し対応が難しいかもしれませんが今週中のリリース前に"
            "修正をご検討いただけますと幸いです。検証環境でリトライ時の排他制御とログ出力を必ず確認してください。"
            "影響範囲は決済API連携モジュール全体です。"
        ),
        "story_points": 8,
        "dependency_count": 4,
        "reviewer_load": 0.85,
        "pr_churn_lines": 420,
        "spec_revisions": 4,
        "cross_team_handoffs": 4,
        "has_unanswered_question": 1,
        "status": "In Review",
        "team": "Tokyo-Pune Payments",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-102",
        "title": "Idempotency key enforcement for payment retry endpoint",
        "raw_text": (
            "Prevent duplicate payment settlement charges when mobile clients retry checkout requests. "
            "Acceptance criteria:\n"
            "- Enforce idempotency key header with concurrency lock\n"
            "- Return cached response on duplicate submission\n"
            "- Emit structured audit logging for rejected retries\n"
            "- Verify behavior in staging environment before production rollout"
        ),
        "story_points": 5,
        "dependency_count": 2,
        "reviewer_load": 0.55,
        "pr_churn_lines": 210,
        "spec_revisions": 2,
        "cross_team_handoffs": 2,
        "has_unanswered_question": 0,
        "status": "In Progress",
        "team": "Tokyo-Pune Payments",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-103",
        "title": "RBAC permission check missing on admin CSV export",
        "raw_text": (
            "本番環境の管理画面CSVエクスポートにて、一般ユーザーでも権限チェックを回避できる不具合が見つかりました。"
            "セキュリティ上の重大なリスクのため、早急にご確認の上、本日中に切り戻しまたは修正パッチをご対応ください。"
            "認証トークン検証と個人情報暗号化の確認もお願いいたします。"
        ),
        "story_points": 5,
        "dependency_count": 3,
        "reviewer_load": 0.78,
        "pr_churn_lines": 165,
        "spec_revisions": 1,
        "cross_team_handoffs": 3,
        "has_unanswered_question": 0,
        "status": "Blocked",
        "team": "Tokyo Security Ops",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-104",
        "title": "Add rate limiting and timeout guards to partner API integration",
        "raw_text": (
            "External carrier API integration causes cascading timeout errors during peak traffic hours. "
            "Acceptance criteria:\n"
            "- Set 3-second HTTP timeout with exponential backoff retry logic\n"
            "- Add circuit breaker fallback and monitoring alerts\n"
            "- Write unit tests covering timeout and HTTP 503 responses"
        ),
        "story_points": 5,
        "dependency_count": 2,
        "reviewer_load": 0.45,
        "pr_churn_lines": 260,
        "spec_revisions": 1,
        "cross_team_handoffs": 2,
        "has_unanswered_question": 0,
        "status": "In Progress",
        "team": "Osaka-Bengaluru Platform",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-105",
        "title": "Invoice PDF search latency degradation after batch import",
        "raw_text": (
            "月次バッチ取り込み後に請求書検索で性能劣化が発生しており、5秒以上のタイムアウトが頻発しています。"
            "お手数ですがRedisキャッシュの導入とインデックス改修について、納期に間に合うかご確認いただけますでしょうか。"
            "監視ダッシュボードへP95レスポンス時間も追加してほしいです。"
        ),
        "story_points": 8,
        "dependency_count": 3,
        "reviewer_load": 0.72,
        "pr_churn_lines": 380,
        "spec_revisions": 3,
        "cross_team_handoffs": 3,
        "has_unanswered_question": 1,
        "status": "In Review",
        "team": "Tokyo-Pune Core",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-106",
        "title": "Optimize invoice search queries with Redis caching",
        "raw_text": (
            "Address performance degradation observed in invoice search after nightly batch jobs. "
            "Acceptance criteria:\n"
            "- Add composite database index on tenant_id and created_at\n"
            "- Cache hot invoice query results in Redis with 10-minute TTL\n"
            "- Export P95 latency metric to monitoring dashboard"
        ),
        "story_points": 5,
        "dependency_count": 1,
        "reviewer_load": 0.40,
        "pr_churn_lines": 180,
        "spec_revisions": 1,
        "cross_team_handoffs": 1,
        "has_unanswered_question": 0,
        "status": "Ready for QA",
        "team": "Tokyo-Pune Core",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-107",
        "title": "Clarify specification for multi-currency tax rounding",
        "raw_text": (
            "多通貨対応の仕様について、日本円と米ドルの端数処理ルールが画面ごとに異なっています。"
            "次スプリントの工数見積もり前に、切り捨てか四捨五入かをご相談させてください。"
            "大きな問題ではないかもしれませんが、将来的な不具合を防ぐため統一したいと考えております。"
        ),
        "story_points": 3,
        "dependency_count": 2,
        "reviewer_load": 0.50,
        "pr_churn_lines": 95,
        "spec_revisions": 3,
        "cross_team_handoffs": 3,
        "has_unanswered_question": 1,
        "status": "Open",
        "team": "Tokyo-Pune Payments",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-108",
        "title": "Migrate legacy session tokens to encrypted JWT rotation",
        "raw_text": (
            "Upgrade user authentication flow from static session tokens to short-lived encrypted JWTs with refresh rotation. "
            "Acceptance criteria:\n"
            "- Encrypt refresh tokens at rest using AES-256\n"
            "- Support seamless rollback flag in production environment\n"
            "- Log failed authentication attempts for audit logging"
        ),
        "story_points": 13,
        "dependency_count": 5,
        "reviewer_load": 0.88,
        "pr_churn_lines": 690,
        "spec_revisions": 5,
        "cross_team_handoffs": 5,
        "has_unanswered_question": 1,
        "status": "In Progress",
        "team": "Tokyo Security Ops",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-109",
        "title": "Post-mortem preventive alert for webhook outage",
        "raw_text": (
            "先週の障害に対する再発防止策として、外部Webhookの失敗率が2%を超えた場合に自動監視アラートを発報する仕組みを追加したいです。"
            "可能であれば来週の検証環境リリースに合わせて進めていただけますと助かります。"
        ),
        "story_points": 3,
        "dependency_count": 1,
        "reviewer_load": 0.32,
        "pr_churn_lines": 110,
        "spec_revisions": 1,
        "cross_team_handoffs": 1,
        "has_unanswered_question": 0,
        "status": "Ready for QA",
        "team": "Osaka-Bengaluru Platform",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-110",
        "title": "Add automated rollback smoke test to CI pipeline",
        "raw_text": (
            "After last week's staging incident, add an automated rollback verification check to GitHub Actions. "
            "Acceptance criteria:\n"
            "- Validate previous container tag health endpoint\n"
            "- Alert Slack channel if rollback takes longer than 120 seconds\n"
            "- Document blast radius checklist in repository README"
        ),
        "story_points": 2,
        "dependency_count": 0,
        "reviewer_load": 0.25,
        "pr_churn_lines": 75,
        "spec_revisions": 0,
        "cross_team_handoffs": 1,
        "has_unanswered_question": 0,
        "status": "Done",
        "team": "Osaka-Bengaluru Platform",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-111",
        "title": "Update dark-mode contrast for analytics chart legends",
        "raw_text": (
            "Improve accessibility contrast ratio of dashboard legend labels to meet WCAG AA standards. "
            "Acceptance criteria:\n"
            "- Adjust muted legend text colors to minimum 4.5:1 ratio\n"
            "- Confirm responsive layout on 1280px laptop viewport"
        ),
        "story_points": 1,
        "dependency_count": 0,
        "reviewer_load": 0.20,
        "pr_churn_lines": 40,
        "spec_revisions": 0,
        "cross_team_handoffs": 1,
        "has_unanswered_question": 0,
        "status": "Done",
        "team": "Tokyo-Pune Core",
        "sprint_name": "Sprint 24",
    },
    {
        "ticket_key": "DB-112",
        "title": "Export audit log events to immutable cloud storage",
        "raw_text": (
            "コンプライアンス監査の仕様に基づき、ユーザー権限変更と認証失敗のログ出力を改ざん防止ストレージへ日次アーカイブする必要があります。"
            "暗号化方式と保持期間（7年）を満たすかご確認のほどよろしくお願いいたします。"
            "納期が月末に迫っているため、懸念点があればお早めに共有ください。"
        ),
        "story_points": 8,
        "dependency_count": 4,
        "reviewer_load": 0.80,
        "pr_churn_lines": 510,
        "spec_revisions": 2,
        "cross_team_handoffs": 4,
        "has_unanswered_question": 1,
        "status": "In Review",
        "team": "Tokyo Security Ops",
        "sprint_name": "Sprint 24",
    },
]

SEED_PR_CHECKS = [
    {
        "ticket_key": "DB-101",
        "pr_title": "feat(payments): add idempotency check for checkout API",
        "pr_url": "https://github.com/devbridge-demo/payments-api/pull/412",
        "repo_name": "devbridge-demo/payments-api",
        "spec_text": (
            "- Enforce idempotency key header with concurrency lock on checkout endpoint\n"
            "- Return cached payment settlement response on duplicate submission\n"
            "- Emit structured audit logging when duplicate request is blocked\n"
            "- Add retry logic timeout handling and staging integration tests"
        ),
        "diff_text": """diff --git a/src/payments/checkout.py b/src/payments/checkout.py
index 4a2bc11..91f3e02 100644
--- a/src/payments/checkout.py
+++ b/src/payments/checkout.py
@@ -18,6 +18,22 @@ def process_checkout(request, db, redis_client):
+    idempotency_key = request.headers.get("Idempotency-Key")
+    if not idempotency_key:
+        raise HTTPException(status_code=400, detail="Missing Idempotency-Key header")
+
+    lock_key = f"checkout:lock:{idempotency_key}"
+    acquired = redis_client.set(lock_key, "1", nx=True, ex=30)
+    if not acquired:
+        cached = redis_client.get(f"checkout:resp:{idempotency_key}")
+        if cached:
+            return JSONResponse(status_code=200, content=json.loads(cached))
+        raise HTTPException(status_code=409, detail="Duplicate submission in progress")
+
     charge = charge_gateway(request.amount, request.currency)
+    redis_client.set(f"checkout:resp:{idempotency_key}", json.dumps(charge), ex=86400)
     return charge
diff --git a/src/payments/promo.py b/src/payments/promo.py
index 12de881..56ab010 100644
--- a/src/payments/promo.py
+++ b/src/payments/promo.py
@@ -40,2 +40,3 @@ def apply_promo_discount(amount, code):
+    # Unrelated tweak to holiday promo banner discount
+    if code == "WINTER26":
+        return amount * 0.90""",
    },
    {
        "ticket_key": "DB-103",
        "pr_title": "fix(security): enforce admin RBAC authorization on CSV export",
        "pr_url": "https://github.com/devbridge-demo/admin-portal/pull/188",
        "repo_name": "devbridge-demo/admin-portal",
        "spec_text": (
            "- Enforce role authorization check for admin users on CSV export route\n"
            "- Validate authentication JWT token expiration and signature\n"
            "- Encrypt exported PII columns before download\n"
            "- Record audit logging entry for every export event"
        ),
        "diff_text": """diff --git a/app/routes/export.py b/app/routes/export.py
index 7c11a20..88fd231 100644
--- a/app/routes/export.py
+++ b/app/routes/export.py
@@ -12,4 +12,11 @@ def export_customers_csv(current_user=Depends(verify_jwt_token)):
+    if current_user.role != "admin":
+        logger.warning("unauthorized_export_attempt", extra={"user_id": current_user.id})
+        raise HTTPException(status_code=403, detail="Admin authorization required")
+    logger.info("audit_log_csv_export", extra={"actor": current_user.id, "event": "export"})
+    rows = encrypt_pii_columns(load_customer_rows())
+    return stream_csv(rows)
diff --git a/tests/test_export_auth.py b/tests/test_export_auth.py
new file mode 100644
+++ b/tests/test_export_auth.py
@@ -0,0 +1,12 @@
+def test_non_admin_blocked_from_csv_export(client, user_jwt_token):
+    resp = client.get("/api/export/csv", headers={"Authorization": f"Bearer {user_jwt_token}"})
+    assert resp.status_code == 403
+def test_expired_authentication_token_rejected(client, expired_token):
+    resp = client.get("/api/export/csv", headers={"Authorization": f"Bearer {expired_token}"})
+    assert resp.status_code == 401""",
    },
    {
        "ticket_key": "DB-106",
        "pr_title": "perf(invoices): add Redis cache and tenant composite index",
        "pr_url": "https://github.com/devbridge-demo/billing-core/pull/97",
        "repo_name": "devbridge-demo/billing-core",
        "spec_text": (
            "- Add composite database index on tenant_id and created_at\n"
            "- Cache hot invoice search results in Redis with 10-minute TTL\n"
            "- Export P95 latency metric to monitoring dashboard"
        ),
        "diff_text": """diff --git a/migrations/0042_invoice_index.sql b/migrations/0042_invoice_index.sql
new file mode 100644
+++ b/migrations/0042_invoice_index.sql
@@ -0,0 +1,2 @@
+CREATE INDEX CONCURRENTLY idx_invoices_tenant_created
+ON invoices (tenant_id, created_at DESC);
diff --git a/src/invoices/search.py b/src/invoices/search.py
index 3b20aa1..91ce104 100644
--- a/src/invoices/search.py
+++ b/src/invoices/search.py
@@ -24,6 +24,14 @@ def search_invoices(tenant_id, query, redis_client):
+    cache_key = f"inv_search:{tenant_id}:{query}"
+    cached = redis_client.get(cache_key)
+    if cached:
+        return json.loads(cached)
     results = db.query_invoices(tenant_id=tenant_id, term=query)
+    redis_client.setex(cache_key, 600, json.dumps(results))
     return results""",
    },
    {
        "ticket_key": "DB-104",
        "pr_title": "feat(carrier): add HTTP timeout and retry logic",
        "pr_url": "https://github.com/devbridge-demo/logistics-hub/pull/254",
        "repo_name": "devbridge-demo/logistics-hub",
        "spec_text": (
            "- Set 3-second HTTP timeout with exponential backoff retry logic\n"
            "- Add circuit breaker fallback and monitoring alerts\n"
            "- Write unit tests covering timeout and HTTP 503 responses"
        ),
        "diff_text": """diff --git a/src/integrations/carrier_client.py b/src/integrations/carrier_client.py
index 99bc101..10ea443 100644
--- a/src/integrations/carrier_client.py
+++ b/src/integrations/carrier_client.py
@@ -8,4 +8,17 @@ import httpx
+def fetch_shipment_status(tracking_id: str):
+    for attempt in range(3):
+        try:
+            resp = httpx.get(f"{CARRIER_URL}/{tracking_id}", timeout=3.0)
+            if resp.status_code == 503:
+                time.sleep(0.5 * (2 ** attempt))
+                continue
+            resp.raise_for_status()
+            return resp.json()
+        except httpx.TimeoutException:
+            time.sleep(0.5 * (2 ** attempt))
+    emit_monitoring_alert("carrier_api_timeout", tracking_id)
+    raise CarrierUnavailableError("Circuit fallback triggered")
diff --git a/tests/test_carrier_client.py b/tests/test_carrier_client.py
new file mode 100644
+++ b/tests/test_carrier_client.py
@@ -0,0 +1,10 @@
+def test_carrier_timeout_and_503_retry(monkeypatch):
+    assert call_with_mocked_503_then_timeout() is not None""",
    },
]

# Labeled cross-lingual retrieval evaluation benchmark pairs (query_en -> expected ticket keys)
RETRIEVAL_EVAL_QUERIES = [
    ("checkout double charge race condition", ["DB-101", "DB-102"]),
    ("CSV export permission security vulnerability", ["DB-103"]),
    ("invoice search latency Redis cache degradation", ["DB-105", "DB-106"]),
    ("multi currency rounding specification", ["DB-107"]),
    ("webhook outage preventive monitoring alert", ["DB-109"]),
    ("immutable encrypted audit log storage compliance", ["DB-112"]),
    ("payment retry idempotency lock", ["DB-101", "DB-102"]),
    ("rollback smoke test container health", ["DB-110"]),
]
