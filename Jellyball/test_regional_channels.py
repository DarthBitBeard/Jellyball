"""Opt-in Canadian (issue #74) and French (issue #80) always-live channels.

Beyond the catalog entries, these need the language filter to know that a
channel can be a foreign edition by definition: with the default English
preference a provider listing such as "beIN Sports 1 France" was skipped before
it was opened, so a French channel could never find a stream."""

import asyncio
import unittest
from unittest.mock import AsyncMock, patch

import catalog
import failover
import routes_engine
import scrapers
import stream_language
from leagues import CANADA_SPORTS_GROUP_KEY, FRANCE_SPORTS_GROUP_KEY, OPTIONAL_GROUP_KEYS
from plugins.builtin.daddylive.provider import DaddyLiveScraper
from plugins.builtin.thetvapp.provider import TheTVAppScraper
from sports_catalog import OPTIONAL_SPECIAL_CHANNELS, SPECIAL_CHANNELS
from state import new_channel_state, stream_state

GROUPS = {CANADA_SPORTS_GROUP_KEY: "Canadian Sports Channels", FRANCE_SPORTS_GROUP_KEY: "French Sports Channels"}
BY_KEY = {channel.key: channel for channel in OPTIONAL_SPECIAL_CHANNELS}

# A 24/7 directory in the layout of fixtures/providers/daddylive.
DIRECTORY = "".join(
    f'<a href="watch.php?id={number}" data-title="{name}"><div>{name}</div></a>'
    for number, name in enumerate((
        "beIN Sports 1 France", "beIN Sports 1 Arabic", "beIN Sports 1 Turkey", "beIN Sports 2 France",
        "Canal+ France", "Canal+ Sport France", "Canal+ Sport Poland", "TSN1", "TSN 2 Canada", "TSN 4K",
        "Sportsnet Ontario Canada", "Sportsnet Pittsburgh", "ESPN USA", "ESPN Deportes", "ESPN France",
    ), start=1)
)


def _prefs(*languages, mode="prefer"):
    return patch.dict(stream_language._cache, {"languages": list(languages), "mode": mode, "at": 10**12})


def _listed(channel_key):
    """The listings a directory scan opens for a catalog channel."""
    data = {"catalog_key": f"special:{channel_key}"}
    channel = catalog._special_channel_for(data)
    matches = []
    with stream_language.channel_edition(*catalog.channel_edition(data)):
        DaddyLiveScraper()._parse_channel_matches_from_html(
            DIRECTORY, "https://directory.example.test/24-7-channels.php", list(channel.search_terms), matches, set(),
        )
    return [title for _, _, title in matches]


class CatalogTests(unittest.TestCase):
    def test_the_channels_the_issues_ask_for_are_offered(self):
        names = {group: [c.name for c in OPTIONAL_SPECIAL_CHANNELS if c.group_title == title] for group, title in GROUPS.items()}
        self.assertEqual(names[CANADA_SPORTS_GROUP_KEY], [
            "TSN1", "TSN2", "TSN3", "TSN4", "TSN5", "TSN 4K", "Sportsnet Ontario", "Sportsnet East", "Sportsnet West",
            "Sportsnet Pacific", "Sportsnet One", "Sportsnet 360", "CBC Television",
        ])
        self.assertEqual(names[FRANCE_SPORTS_GROUP_KEY], [
            "beIN Sports 1 France", "beIN Sports 2 France", "beIN Sports 3 France",
            *(f"beIN Sports MAX {n} France" for n in range(4, 11)),
            "Canal+ France", "Canal+ Foot", "Canal+ Sport France", "Canal+ Sport 360", "Canal+ Formula 1", "RMC Sport 1",
            "Eurosport 1 France", "Eurosport 2 France", "L'Equipe",
        ])

    def test_each_group_is_opt_in_and_lists_only_its_own_channels(self):
        self.assertEqual(catalog._optional_catalog_entries(()), [])
        for group, title in GROUPS.items():
            with self.subTest(group=group):
                self.assertIn(group, OPTIONAL_GROUP_KEYS)
                entries = catalog._optional_catalog_entries((group,))
                self.assertEqual([e["name"] for e in entries], [c.name for c in OPTIONAL_SPECIAL_CHANNELS if c.group_title == title])
                for entry in entries:
                    self.assertTrue(entry["always_live"])
                    self.assertEqual(catalog.catalog_group_key(entry), group)
                    self.assertEqual(catalog._channel_group_title(entry), title)

    def test_every_optional_channel_belongs_to_a_known_group(self):
        entries = catalog._optional_catalog_entries(OPTIONAL_GROUP_KEYS)
        self.assertEqual(sum(e["content_type"] == "channel" for e in entries), len(OPTIONAL_SPECIAL_CHANNELS))


class MatchingTests(unittest.TestCase):
    # Provider channel names -> the one channel that may take them.
    PROVIDER_NAMES = {
        "TSN1": "ca_tsn_1", "TSN 1 HD": "ca_tsn_1", "TSN 4 Canada": "ca_tsn_4", "TSN4": "ca_tsn_4",
        "TSN 4K": "ca_tsn_4k", "Sportsnet Ontario": "ca_sportsnet_ontario", "SportsNet One": "ca_sportsnet_one",
        "Sportsnet 360 (1080p)": "ca_sportsnet_360", "CBC CA": "ca_cbc", "CBC Television": "ca_cbc",
        "beIN SPORTS 1 France": "fr_bein_sports_1", "beIN SPORTS MAX 10 France": "fr_bein_sports_max_10",
        "CANAL+ France": "fr_canal_plus", "Canal+ Foot France": "fr_canal_plus_foot",
        "Canal+ Sport France": "fr_canal_plus_sport", "Canal+ Sport360": "fr_canal_plus_sport_360",
        "Canal+ Formula 1": "fr_canal_plus_formula_1", "RMC Sport 1 France": "fr_rmc_sport_1", "Eurosport 2 France": "fr_eurosport_2", "L'Equipe France": "fr_lequipe",
    }
    # Same brand, another channel or another country's edition.
    NOT_OURS = (
        "beIN Sports 1", "beIN Sports 1 Arabic", "beIN Sports MAX 4 Turkey", "Canal+ Sport Poland", "Canal+ Kids",
        "Eurosport 1 Spain", "RMC Story", "CBC", "CBC Sport", "CBC News Network", "CBC Kids", "CNBC",
        "TSN The Ocho", "L'Equipe Live1", "Sportsnet Pittsburgh", "Spectrum SportsNet", "SportsNet New York",
    )

    def test_each_provider_name_matches_exactly_one_channel(self):
        every = (*SPECIAL_CHANNELS, *OPTIONAL_SPECIAL_CHANNELS)
        for name, key in self.PROVIDER_NAMES.items():
            with self.subTest(name=name):
                self.assertEqual([c.key for c in every if scrapers._channel_term_matches(name, list(c.search_terms))], [key])

    def test_other_editions_and_spin_offs_match_none(self):
        for name in self.NOT_OURS:
            with self.subTest(name=name):
                self.assertEqual([c.key for c in BY_KEY.values() if scrapers._channel_term_matches(name, list(c.search_terms))], [])

    def test_a_national_team_is_not_mistaken_for_a_channel(self):
        # TheTVApp falls back to the fuzzy team matcher, for which the country in
        # "canal+ france" alone is a full match with "France vs Argentina".
        def best(channel, *titles):
            html = "".join(f'<a href="/watch/{n}">{title}</a>' for n, title in enumerate(titles))
            terms = list(channel.search_terms)
            with _prefs("eng"), stream_language.channel_edition(channel.language, channel.region):
                return TheTVAppScraper()._find_best_channel_match(html, terms, terms, "https://tv.example.test/tv/")[2]

        games = ("France vs Argentina", "Canada vs United States", "Ontario Reign vs San Diego Gulls")
        for channel in OPTIONAL_SPECIAL_CHANNELS:
            if channel.group_title in GROUPS.values():
                with self.subTest(channel=channel.key):
                    self.assertEqual(best(channel, *games), "")
                    self.assertEqual(best(channel, *games, channel.name), channel.name)


class LanguageTests(unittest.TestCase):
    def test_an_english_viewer_still_finds_the_french_edition(self):
        for mode in stream_language.MODES:
            with self.subTest(mode=mode), _prefs("eng", mode=mode):
                self.assertEqual(_listed("fr_bein_sports_1"), ["beIN Sports 1 France"])
                self.assertEqual(_listed("fr_canal_plus"), ["Canal+ France"])
                self.assertEqual(_listed("fr_canal_plus_sport"), ["Canal+ Sport France"])

    def test_a_canada_tag_does_not_hide_a_canadian_channel(self):
        for languages in (("eng",), ("fra",), ("spa", "eng")):
            with self.subTest(languages=languages), _prefs(*languages):
                self.assertEqual(_listed("ca_tsn_1"), ["TSN1"])
                self.assertEqual(_listed("ca_tsn_2"), ["TSN 2 Canada"])
                self.assertEqual(_listed("ca_sportsnet_ontario"), ["Sportsnet Ontario Canada"])

    def test_other_channels_keep_the_viewers_languages(self):
        with _prefs("eng"):
            self.assertEqual(_listed("espn"), ["ESPN USA"])
            self.assertEqual(stream_language.preferred_languages(), ["eng"])

    def test_the_channels_language_leads_only_inside_its_own_search(self):
        french = {"match_title": "beIN Sports 1 France"}
        with _prefs("eng", mode="only"):
            with stream_language.channel_edition("fra"):
                self.assertEqual(stream_language.preferred_languages(), ["fra", "eng"])
                self.assertFalse(stream_language.is_excluded(french))
            self.assertEqual(stream_language.preferred_languages(), ["eng"])
            self.assertTrue(stream_language.is_excluded(french))


class SearchTests(unittest.TestCase):
    TEAM_ID = "special_fr_bein_sports_1_test"

    def setUp(self):
        channel = BY_KEY["fr_bein_sports_1"]
        stream_state[self.TEAM_ID] = new_channel_state(
            name=channel.name, query=channel.name, category="special", content_type="channel",
            search_terms=list(channel.search_terms), always_live=True, catalog_key=f"special:{channel.key}",
        )
        self.addCleanup(stream_state.pop, self.TEAM_ID, None)

    def _languages_seen(self, search):
        seen = []

        async def scrape(*args, **kwargs):
            seen.append(stream_language.preferred_languages())
            return []

        with _prefs("eng"), patch.object(failover, "master_scrape", scrape):
            asyncio.run(search())
            self.assertEqual(stream_language.preferred_languages(), ["eng"])
        return seen

    def test_the_scheduled_search_runs_in_the_channels_language(self):
        self.assertEqual(self._languages_seen(lambda: failover._trigger_scrape_unlocked(self.TEAM_ID, force=True)), [["fra", "eng"]])

    def test_the_emergency_search_runs_in_the_channels_language(self):
        self.assertEqual(self._languages_seen(lambda: failover.emergency_rescrape(self.TEAM_ID))[:1], [["fra", "eng"]])

    def test_switching_to_only_english_keeps_a_french_channels_streams(self):
        stream_state[self.TEAM_ID]["candidates"] = [{"url": "https://a.example.test/1", "match_title": "beIN Sports 1 France"}]
        with _prefs("eng", mode="only"), patch.object(failover, "trigger_scrape", AsyncMock()), \
                patch("state._spawn_background_task", lambda coro, *_: coro.close()):
            routes_engine._rescrape_always_live_channels()
        self.assertEqual(len(stream_state[self.TEAM_ID]["candidates"]), 1)


if __name__ == "__main__":
    unittest.main()
