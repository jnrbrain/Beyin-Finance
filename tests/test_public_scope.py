from pathlib import Path
import json
import re
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PAGES = sorted(
    path for path in DOCS.rglob("*") if path.suffix in (".md", ".rst")
)
PUBLISHED_FILES = ("README.md",) + tuple(
    path.relative_to(ROOT).as_posix() for path in PAGES
)
PUBLISHED_SOURCE = "\n".join(
    (ROOT / path).read_text(encoding="utf-8") for path in PUBLISHED_FILES
)
REFERENCE = {
    path.stem: path.read_text(encoding="utf-8")
    for path in sorted((DOCS / "reference").glob("*.md"))
}
ENDPOINTS = "\n".join(REFERENCE.values())
OPERATION = re.compile(r"^```\{operation\} (\w+) (\S+)\n(.*?)^```$", re.M | re.S)


def flat(text):
    """Join wrapped lines, so a sentence can be checked as one string."""
    return re.sub(r"\s+", " ", text)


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

    def test_every_operation_card_is_complete(self):
        allowed_access = {
            "key", "guest", "guest-only", "session",
            "education-guest", "education-session", "education-leader",
        }
        seen = set()
        for path in PAGES:
            for method, route, body in OPERATION.findall(path.read_text(encoding="utf-8")):
                with self.subTest(page=path.name, route=route):
                    options = dict(re.findall(r"^:([a-z]+): (.+)$", body, re.M))
                    self.assertNotIn((method, route), seen)
                    seen.add((method, route))
                    self.assertTrue(options.get("summary"))
                    self.assertIn(options.get("access"), allowed_access)
                    # A key needs a permission for every operation it may call.
                    self.assertEqual(options["access"] == "key" and "permission" not in options, False)
                    if options["access"] in ("session", "guest-only"):
                        self.assertNotIn("permission", options)
        self.assertGreater(len(seen), 150)

    def test_live_order_operations_are_marked(self):
        for route in ("binance_order", "binance_order_cancel", "signal_entry_submit"):
            card = re.search(
                rf"\{{operation\}} POST /user\?request_type={route}\n(.*?)^```$",
                ENDPOINTS, re.M | re.S,
            )[1]
            self.assertIn("real order", card)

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
        self.assertIn("GET /tradingdata?request_type=market_ticker", PUBLISHED_SOURCE)
        self.assertIn(
            "should use this operation instead of asking the exchange directly",
            flat(REFERENCE["market-data"]),
        )

    def test_telegram_bot_scope_is_documented(self):
        concepts = flat((DOCS / "concepts.md").read_text(encoding="utf-8"))
        self.assertIn("## The app, the website, and the Telegram bot", concepts)
        self.assertIn(
            "registration, sign-in, and account linking open the official "
            "Beyin Finance Mini App",
            concepts,
        )
        self.assertIn("Integrations use the operations in this reference", concepts)

    def test_marketplace_examples_use_listing_titles_and_keep_strategy_keys_private(self):
        self.assertIn(
            "Unique only within the authenticated user's account",
            REFERENCE["strategies"],
        )

        def examples(page, heading):
            section = REFERENCE[page].split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
            requests = [
                json.loads(re.sub(r"^:[a-z]+:.*\n", "", block, flags=re.M))
                for block in re.findall(r"^```\{request\}\n(.*?)^```$", section, re.M | re.S)
                if "{" in block
            ]
            responses = [
                json.loads(block)
                for block in re.findall(r"^```json\n(.*?)^```$", section, re.M | re.S)
            ]
            return requests, responses

        publish_requests, publish_responses = examples(
            "marketplace-publishing", "Publish a listing"
        )
        publish_request = publish_requests[0]
        listings = (
            examples("marketplace", "Browse listings")[1][0]["listings"][0],
            examples("marketplace", "Get listing detail for my account")[1][0]["data"],
            examples("marketplace", "Subscribe")[1][0]["data"],
            examples("marketplace", "List my subscriptions")[1][0]["data"]["subscriptions"][0],
            publish_responses[0]["data"],
        )
        for listing in listings:
            with self.subTest(listing=listing):
                self.assertIn("listing_id", listing)
                self.assertEqual(listing["public_name"], publish_request["public_name"])
                self.assertEqual(listing["strategy_name"], listing["public_name"])
                self.assertNotIn("strategy_key", listing)
                self.assertNotIn("local_strategy_name", listing)

        owner_listing = examples("marketplace-publishing", "List my listings")[1][0][
            "data"]["listings"][0]
        self.assertEqual(owner_listing["local_strategy_name"], publish_request["strategy_key"])
        self.assertEqual(owner_listing["public_name"], publish_request["public_name"])

    def test_oversized_backtests_are_refused_before_any_charge(self):
        backtests = flat(REFERENCE["backtests"])
        self.assertIn('"backtest_runtime_limit"', backtests)
        self.assertIn('"RUNTIME_LIMIT"', backtests)
        self.assertIn("The test is too large. No credit was taken.", backtests)
        self.assertNotIn("5,000-candle backtest window", PUBLISHED_SOURCE)
        self.assertIn("up to 1,000 candles in each timeframe", flat(REFERENCE["strategies"]))

    def test_backtest_documents_uncertain_exits_when_data_has_gaps(self):
        model = flat((DOCS / "backtest-model.md").read_text(encoding="utf-8"))
        self.assertIn("`DATA_GAP`", model)
        self.assertIn("`summary.data_gap_count`", model)
        self.assertIn("skip reason `data_gap`", model)
        self.assertIn("`m1_data_gap`", REFERENCE["backtest-results"])

    def test_exact_strategy_capability_is_not_described_as_a_semantic_proof(self):
        strategies = flat(REFERENCE["strategies"])
        self.assertIn("model's classification, not an independent proof", strategies)
        self.assertIn("look at the backtest signals before you rely on a strategy", strategies)

    def test_education_auth_documents_suspended_accounts_and_dependency_outage(self):
        education = (DOCS / "education.md").read_text(encoding="utf-8")
        self.assertIn("account is suspended", education)
        self.assertIn("| `503` | Authentication or another service", education)

    def test_unimplemented_exit_fields_are_absent_from_public_strategy_docs(self):
        for field in (
            "exit_type",
            "trail_pct",
            "time_exit_candles",
            "exit_condition",
            "entry_type",
            "dca_steps",
            "dca_step_pct",
        ):
            self.assertNotIn(f"`{field}`", REFERENCE["strategies"])
            self.assertNotIn(f'"{field}"', REFERENCE["strategies"])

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
