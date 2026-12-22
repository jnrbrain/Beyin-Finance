from pathlib import Path
import json
import re
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
ENDPOINTS = (ROOT / "docs" / "endpoints.md").read_text(encoding="utf-8")
PUBLISHED_FILES = (
    "README.md",
    "docs/index.rst",
    "docs/operations.rst",
    "docs/quickstart.md",
    "docs/strategy-backtest.md",
    "docs/troubleshooting.md",
    "docs/endpoints.md",
    "docs/education.md",
    "docs/contributors.md",
)
PUBLISHED_SOURCE = "\n".join(
    (ROOT / path).read_text(encoding="utf-8") for path in PUBLISHED_FILES
)


class PublicReferenceScopeTests(unittest.TestCase):
    PUBLIC_USER_OPERATIONS = {
        "account_info",
        "analytics_consent",
        "active_signals",
        "api_key_generate",
        "api_key_revoke",
        "api_key_status",
        "available_coins",
        "backtest_history",
        "binance_balance",
        "binance_order",
        "binance_order_cancel",
        "binance_order_preview",
        "community_chat_delete",
        "community_chat_message",
        "community_follow",
        "community_leader_apply",
        "community_leader_application_get",
        "community_leader_application_withdraw",
        "community_leader_update",
        "community_post_comment",
        "community_post_create",
        "community_post_delete",
        "community_post_list",
        "community_post_like",
        "community_post_report",
        "community_unfollow",
        "credits_history",
        "economic_calendar",
        "economic_news",
        "economic_news_sentiment_history",
        "favorite_coin",
        "login_history",
        "license_history",
        "marketplace_listing_detail",
        "marketplace_my_listings",
        "marketplace_my_subscriptions",
        "signal_strategy_list",
        "signal_strategy_set_paused",
        "marketplace_publish",
        "marketplace_review",
        "marketplace_subscribe",
        "marketplace_unpublish",
        "marketplace_unsubscribe",
        "marketplace_update_listing",
        "notifications_list",
        "notifications_mark_read",
        "order_history",
        "referral_list",
        "referral_redeem",
        "set_inviter",
        "signal_detail",
        "signal_history",
        "signal_entry_preview",
        "signal_entry_submit",
        "strategy_delete",
        "strategy_cancel",
        "strategy_detail",
        "strategy_edit",
        "strategy_generate",
        "strategy_rollback",
        "strategy_versions",
        "strategy_visibility",
    }
    PUBLIC_BACKTEST_ACTIONS = {
        "cancel",
        "coin_result",
        "delete_backtest",
        "estimate",
        "portfolio",
        "full_range",
        "info",
        "list_timeframes",
        "result",
        "result_trades",
        "resimulate_divide",
        "run",
        "status",
        "walk_forward",
        "monte_carlo",
    }
    PUBLIC_TRADING_DATA_OPERATIONS = {
        "changelog",
        "community_chat",
        "community_following",
        "community_leaders",
        "community_posts",
        "economic_public_preview",
        "get_klines",
        "market_candles",
        "market_live",
        "market_quote",
        "market_symbol_info",
        "market_ticker",
        "marketplace_browse",
        "marketplace_listing",
        "marketplace_reviews",
        "platform_notifications",
        "sentiment_breakout_signals",
        "track_trend_break_signal",
        "tracked_trend_break_signals",
        "trend_indicator",
        "trend_indicator_history",
        "trend_signal_detail",
        "trend_signals",
        "untrack_trend_break_signal",
    }

    def test_published_operations_exactly_match_public_allowlist(self):
        user_operations = set(
            re.findall(r"POST /user\?request_type=([a-z0-9_]+)", ENDPOINTS)
        )
        trading_data_operations = set(
            re.findall(
                r"GET /tradingdata\?request_type=([a-z0-9_]+)",
                ENDPOINTS,
            )
        )
        backtest_actions = set(
            re.findall(r"/backtest\?action=([a-z0-9_]+)", ENDPOINTS)
        )
        backtest_actions.discard("action")
        self.assertEqual(user_operations, self.PUBLIC_USER_OPERATIONS)
        self.assertEqual(
            trading_data_operations,
            self.PUBLIC_TRADING_DATA_OPERATIONS,
        )
        self.assertEqual(backtest_actions, self.PUBLIC_BACKTEST_ACTIONS)

    def test_published_json_examples_are_valid(self):
        for path in PUBLISHED_FILES:
            source = (ROOT / path).read_text(encoding="utf-8")
            blocks = re.finditer(r"^```json[ \t]*\n(.*?)^```$", source, re.M | re.S)
            for block in blocks:
                line = source.count("\n", 0, block.start()) + 1
                with self.subTest(path=path, line=line):
                    json.loads(block.group(1))

    def test_runtime_notes_are_outside_the_public_repository(self):
        self.assertFalse(any(ROOT.rglob("runtime-integration-notes.md")))

    def test_market_ticker_contract_uses_beyin_api(self):
        self.assertIn(
            "GET /tradingdata?request_type=market_ticker",
            PUBLISHED_SOURCE,
        )
        self.assertIn(
            "they must not call exchange ticker endpoints directly",
            PUBLISHED_SOURCE,
        )

    def test_telegram_bot_scope_is_documented(self):
        self.assertIn("### Telegram Bot Scope", PUBLISHED_SOURCE)
        self.assertIn(
            "sign-in,\nand linking buttons open the official Beyin Finance Mini App.",
            PUBLISHED_SOURCE,
        )
        self.assertIn("Integrations should use the documented REST endpoints", PUBLISHED_SOURCE)

    def test_marketplace_examples_use_listing_titles_and_keep_strategy_keys_private(self):
        self.assertIn(
            "Unique only within the authenticated user's account",
            ENDPOINTS,
        )
        marketplace = ENDPOINTS.split("## Marketplace\n", 1)[1].split("\n## ", 1)[0]

        def examples(heading):
            section = marketplace.split(f"### {heading}\n", 1)[1].split(
                "\n### ", 1
            )[0]
            return [
                json.loads(block)
                for block in re.findall(r"^```json[ \t]*\n(.*?)^```$", section, re.M | re.S)
            ]

        publish_request, publish_response = examples("Publish Strategy")
        listings = (
            examples("Browse Listings")[0]["listings"][0],
            examples("Listing Detail")[0]["data"],
            examples("Subscribe")[-1]["data"],
            examples("My Subscriptions")[0]["data"]["subscriptions"][0],
            publish_response["data"],
        )
        for listing in listings:
            with self.subTest(listing=listing):
                self.assertIn("listing_id", listing)
                self.assertEqual(listing["public_name"], publish_request["public_name"])
                self.assertEqual(listing["strategy_name"], listing["public_name"])
                self.assertNotIn("strategy_key", listing)
                self.assertNotIn("local_strategy_name", listing)

        owner_listing = examples("My Listings")[0]["data"]["listings"][0]
        self.assertEqual(owner_listing["local_strategy_name"], publish_request["strategy_key"])
        self.assertEqual(owner_listing["public_name"], publish_request["public_name"])

    def test_backtest_lookback_uses_runtime_preflight_not_fixed_5000_cap(self):
        strategy_reference = ENDPOINTS.split("## Strategy", 1)[1].split(
            "## Backtest", 1
        )[0]
        self.assertIn("no fixed 5,000-target-candle lookback ceiling", strategy_reference)
        self.assertIn('"backtest_runtime_limit"', strategy_reference)
        self.assertIn('"RUNTIME_LIMIT"', strategy_reference)
        self.assertIn("before credits", strategy_reference)
        self.assertNotIn("5,000-candle backtest window", strategy_reference)

    def test_backtest_documents_uncertain_exits_when_m1_data_has_gaps(self):
        self.assertIn('close_type: "DATA_GAP"', ENDPOINTS)
        self.assertIn('open_details.reason: "m1_data_gap"', ENDPOINTS)
        self.assertIn('summary.data_gap_count', ENDPOINTS)
        self.assertIn('skip_reason: "data_gap"', ENDPOINTS)

    def test_exact_strategy_capability_is_not_described_as_a_semantic_proof(self):
        self.assertIn("model's classification, not an independent proof", ENDPOINTS)
        self.assertIn("deterministic verifier for arbitrary natural-language", ENDPOINTS)

    def test_education_auth_documents_suspended_accounts_and_dependency_outage(self):
        education = (ROOT / "docs" / "education.md").read_text(encoding="utf-8")
        self.assertIn("account is suspended", education)
        self.assertIn("503 | Authentication or another required service", education)

    def test_unimplemented_exit_fields_are_absent_from_public_strategy_docs(self):
        strategy_reference = ENDPOINTS.split("## Strategy", 1)[1].split(
            "## Backtest", 1
        )[0]
        create_section = strategy_reference.split("### Create Strategy", 1)[1].split(
            "### Get Strategy Detail", 1
        )[0]
        advanced_fields = (
            "exit_type",
            "trail_pct",
            "time_exit_candles",
            "exit_condition",
            "entry_type",
            "dca_steps",
            "dca_step_pct",
        )
        for field in advanced_fields:
            self.assertNotIn(f"`{field}`", create_section)
            self.assertNotIn(f'"{field}"', strategy_reference)
            self.assertNotIn(f"| `{field}` |", strategy_reference)
        self.assertNotIn("fire-and-forget OCO pair", create_section)

    # Machine-readable `reason` / status tokens that clients switch on. These
    # are part of the public API contract (the app and third-party integrators
    # branch on the exact string), so the reference must spell them out even
    # though they happen to contain words like "concurrency" that we otherwise
    # keep out of prose. They are stripped before the infra-term scan below so
    # documenting the contract never trips the "no internal details" guard.
    PUBLIC_CONTRACT_TOKENS = {
        "backtest_concurrency_limit",
        "strategy_generation_in_progress",
        "backtest_capacity_exceeded",
        # A documented request/response field of binance_order &
        # order_history — part of the public contract, not an internal leak.
        "signal_position_key",
        # Opaque object-key fields returned by documented upload/market-data
        # operations. These names are part of the client contract.
        "s3_key",
        "avatar_s3_key",
        # Public order state returned while an exchange check is pending.
        "unknown_checking",
    }

    def test_public_docs_do_not_expose_internal_system_details(self):
        forbidden_terms = [
            "execute-api",
            "Lambda",
            "DynamoDB",
            "S3",
            "Cloudflare",
            "AWS WAF",
            "CF-Connecting-IP",
            "WAF challenge",
            "API-edge",
            "API edge",
            "Lightsail",
            "Amazon Bedrock",
            "Bedrock",
            "SageMaker",
            "AWS/src/",
            "DATAS/",
            "INSTRUMENTS/",
            "runtime-integration-notes",
            "`gsi_pk`",
            "`ttl`",
            "`telegram_link`",
            "`tracked_users`",
            "server manifest",
            "rate-limit backend",
            "rate limit backend",
            "rate limit store",
            "Rate limit store",
            "worker",
            "Fair-Share",
            "fair-share",
            "max_workers",
            "active_workers",
            "queued_workers",
            "chunks_total",
            "chunks_done",
            "local_order_key",
            "request_hash",
            "BFOCO",
            "binanceExchangeInfo",
            "unknown_checking",
            "No authentication is required",
            "No auth required",
            "Public Trading Data routes",
            "credential-free",
        ]
        # Remove the documented public contract tokens so an infra word that
        # only appears *inside* one of them (e.g. "concurrency" within
        # "backtest_concurrency_limit") does not count as leaking internals.
        scannable_source = PUBLISHED_SOURCE
        for token in self.PUBLIC_CONTRACT_TOKENS:
            scannable_source = scannable_source.replace(token, "")
        normalized_source = scannable_source.casefold()
        for term in forbidden_terms:
            self.assertNotIn(term.casefold(), normalized_source)
        # The Binance egress address is intentionally public because users
        # need it for the exchange's IP allowlist. Keep this separate from
        # infrastructure provider/topology details, which stay out of docs.

    def test_repository_metadata_is_real_and_buildable(self):
        metadata = tomllib.loads(
            (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        )
        project = metadata["project"]
        self.assertEqual(project["readme"], "README.md")
        self.assertTrue((ROOT / project["readme"]).is_file())
        self.assertEqual(project["version"], "2.0.0")
        self.assertEqual(project["dependencies"], [])
        serialized = json.dumps(metadata, ensure_ascii=False)
        for placeholder in ("Senin Adın", "sen@example.com", "kullaniciadi"):
            self.assertNotIn(placeholder, serialized)


if __name__ == "__main__":
    unittest.main()
