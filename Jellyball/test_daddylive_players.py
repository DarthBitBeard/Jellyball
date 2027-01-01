"""DaddyLive's watch page offers seven players; since December 2026 the default
one (Player 1) and its twins answer the playlist only after a Cloudflare
Turnstile check. Player 4 ("player") embeds another host's player without one,
so it is tried first, the watch page itself last, and a search that has
verified streams returns them before the engine's timeout."""

import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import scrapers  # noqa: F401  (loads the plugins before the provider import)
from plugins.builtin.daddylive import provider as dl


class PlayerPagesTests(unittest.TestCase):
    def test_player_four_first_then_the_watch_page(self):
        watch = "https://dlstreams.pk/watch.php?id=35"
        with patch.object(dl, "PLAYER_PATHS", ("player", "stream")):
            self.assertEqual(dl._player_pages(watch), ["https://dlstreams.pk/player/stream-35.php", watch])
        with patch.object(dl, "PLAYER_PATHS", ("stream",)):
            self.assertEqual(dl._player_pages(watch), [watch])
        with patch.object(dl, "PLAYER_PATHS", ()):
            self.assertEqual(dl._player_pages(watch), [watch])

    def test_unreadable_watch_urls_keep_the_old_behaviour(self):
        for url in ("https://dlstreams.pk/watch.php", "https://dlstreams.pk/watch.php?id=abc", "not a url"):
            with self.subTest(url=url):
                self.assertEqual(dl._player_pages(url), [url])

    def test_a_cloudflare_frame_is_recognised(self):
        def page(*urls):
            return SimpleNamespace(frames=[SimpleNamespace(url=u) for u in urls])

        self.assertTrue(dl._challenge_frame(page("https://dlstreams.pk/stream/stream-35.php",
                                                 "https://challenges.cloudflare.com/cdn-cgi/challenge-platform/h/g/turnstile")))
        self.assertFalse(dl._challenge_frame(page("https://dlstreams.pk/player/stream-35.php", "https://wideiptv.top/daddy.php")))
        self.assertFalse(dl._challenge_frame(SimpleNamespace()))
        # Only the frame's host counts, not the name anywhere in its URL.
        self.assertFalse(dl._challenge_frame(page("https://ads.example.test/?ref=challenges.cloudflare.com")))
        self.assertFalse(dl._challenge_frame(page("https://ads.example.test/challenges.cloudflare.com")))
        self.assertFalse(dl._challenge_frame(page("https://challenges.cloudflare.com.example.test/turnstile")))
        self.assertTrue(dl._challenge_frame(page("https://CHALLENGES.cloudflare.com:443/turnstile")))
        # A frame URL that can't be parsed does not hide the challenge behind it.
        self.assertTrue(dl._challenge_frame(page("", "http://[bad", "https://challenges.cloudflare.com/turnstile")))

    def test_the_first_player_with_a_playlist_wins(self):
        provider = dl.DaddyLiveScraper()
        calls = []

        async def capture(browser, page_url, watch_url, score, title):
            calls.append(page_url)
            return [{"url": "https://cdn.example.test/x/index.m3u8"}] if "/player/" in page_url else []

        with patch.object(dl, "PLAYER_PATHS", ("cast", "player", "stream")), \
                patch.object(provider, "_capture_player_playlists", side_effect=capture):
            result = asyncio.run(provider._extract_player_streams(None, "https://dlstreams.pk/watch.php?id=7", 90, "X"))
        self.assertEqual(result, [{"url": "https://cdn.example.test/x/index.m3u8"}])
        self.assertEqual(calls, ["https://dlstreams.pk/cast/stream-7.php", "https://dlstreams.pk/player/stream-7.php"])


class SearchBudgetTests(unittest.TestCase):
    def test_a_search_with_streams_returns_them_before_the_engine_timeout(self):
        provider = dl.DaddyLiveScraper()
        matches = [(f"https://dlstreams.pk/watch.php?id={i}", 80, "Sky Sports Football UK") for i in (35, 3005, 4005)]
        tried = []

        async def extract(browser, url, score, title):
            tried.append(url)
            if url.endswith("=35"):
                return [{"url": f"{url}#m3u8"}]
            await asyncio.sleep(5)  # a channel page whose players never answer
            return []

        async def go():
            with patch.object(provider, "_find_matches", AsyncMock(return_value=matches)), \
                    patch.object(provider, "_extract_player_streams", side_effect=extract), \
                    patch.object(dl, "_verify_provider_streams", AsyncMock(side_effect=lambda s, c: s)), \
                    patch.object(dl.scrapers, "PROVIDER_SEARCH_TIMEOUT", 0.5), \
                    patch.object(dl.LOGGER, "info"):
                loop = asyncio.get_running_loop()
                start = loop.time()
                result = await provider.search(["sky sports football"], browser=SimpleNamespace(is_connected=lambda: True),
                                               http_client=AsyncMock())
                return result, loop.time() - start

        result, elapsed = asyncio.run(go())
        self.assertEqual([r["url"] for r in result], ["https://dlstreams.pk/watch.php?id=35#m3u8"])
        self.assertEqual(len(tried), 2)
        self.assertLess(elapsed, 0.5)


if __name__ == "__main__":
    unittest.main()
