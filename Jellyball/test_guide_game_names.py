"""Guide entries name the scheduled game: ESPN's event name ("Sacramento Kings
at Miami Heat") is kept from the team schedule request, carried on the channel
state as `event_name`, and shown as the game block's title with the Sports
category. Without a name everything reads as before ("<team> Scheduled Event")."""

import asyncio
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

import alerts
import epg
import espn_schedule
import failover
import state
from catalog import xmltv_ts
from test_espn_schedule import NOW, _fetch, _json, _schedule


def _named_schedule(*games):
    payload = _schedule(*(start for start, _ in games))
    for event, (_, name) in zip(payload["events"], games):
        event["name"] = name
    return payload


class EventNameRecordingTests(unittest.TestCase):
    def setUp(self):
        espn_schedule._ESPN_SCHEDULE_CACHE.clear()
        espn_schedule._ESPN_EVENT_NAMES.clear()
        self.addCleanup(espn_schedule._ESPN_EVENT_NAMES.clear)

    def test_each_listed_game_keeps_its_espn_name(self):
        first, second = NOW + timedelta(days=1), NOW + timedelta(days=3)
        payload = _named_schedule((first, "Buffalo Bills at Houston Texans"),
                                  (second, "  Miami Dolphins\n at   Buffalo Bills "))
        (start, _, ok), _ = _fetch(_json(payload), "Buffalo Bills", "Buffalo Bills", "nfl", "buf")
        self.assertTrue(ok)
        self.assertEqual(start, first)
        self.assertEqual(espn_schedule.scheduled_event_name(first, category="nfl", source_id="buf"),
                         "Buffalo Bills at Houston Texans")
        self.assertEqual(espn_schedule.scheduled_event_name(second, category="nfl", source_id="buf"),
                         "Miami Dolphins at Buffalo Bills")

    def test_unknown_start_team_or_missing_name_gives_nothing(self):
        first = NOW + timedelta(days=1)
        payload = _named_schedule((first, "Buffalo Bills at Houston Texans"), (NOW + timedelta(days=2), ""))
        _fetch(_json(payload), "Buffalo Bills", "Buffalo Bills", "nfl", "buf")
        self.assertEqual(espn_schedule.scheduled_event_name(None, category="nfl", source_id="buf"), "")
        self.assertEqual(espn_schedule.scheduled_event_name(first + timedelta(minutes=5), category="nfl",
                                                            source_id="buf"), "")
        self.assertEqual(espn_schedule.scheduled_event_name(NOW + timedelta(days=2), category="nfl",
                                                            source_id="buf"), "")
        self.assertEqual(espn_schedule.scheduled_event_name(first, category="nfl", source_id="mia"), "")

    def test_a_new_request_replaces_the_old_names_and_long_names_are_cut(self):
        first = NOW + timedelta(days=1)
        _fetch(_json(_named_schedule((first, "Old name"))), "Buffalo Bills", "Buffalo Bills", "nfl", "buf")
        espn_schedule._ESPN_SCHEDULE_CACHE.clear()
        _fetch(_json(_named_schedule((first, "x" * 500))), "Buffalo Bills", "Buffalo Bills", "nfl", "buf")
        self.assertEqual(espn_schedule.scheduled_event_name(first, category="nfl", source_id="buf"),
                         "x" * espn_schedule.EVENT_NAME_MAX_LENGTH)


def _team(event_name="", start=None, stop=None):
    return {
        "name": "Miami Heat", "category": "nba", "source_id": "mia", "always_live": False,
        "start_time": xmltv_ts(start) if start else "", "stop_time": xmltv_ts(stop) if stop else "",
        "event_name": event_name,
    }


class GuideTests(unittest.TestCase):
    GUIDE_START = datetime(2026, 12, 20, 20, 0, tzinfo=timezone.utc)
    GUIDE_END = GUIDE_START + timedelta(days=2)
    GAME_START = GUIDE_START + timedelta(hours=3)
    GAME_STOP = GAME_START + timedelta(hours=3)

    def _blocks(self, data):
        with patch.object(epg, "_channel_is_off_season", return_value=False):
            return epg._channel_programmes("nba_mia", data, self.GUIDE_START, self.GUIDE_END, {})

    def test_the_game_block_is_titled_by_the_game_and_listed_as_sports(self):
        before, game, after = self._blocks(_team("Sacramento Kings at Miami Heat", self.GAME_START, self.GAME_STOP))
        self.assertEqual((game["title"], game["category"]), ("Sacramento Kings at Miami Heat", "Sports"))
        self.assertTrue(game["desc"].startswith("Sacramento Kings at Miami Heat. "))
        self.assertEqual((game["start"], game["stop"]), (self.GAME_START, self.GAME_STOP))
        # Standby blocks keep their title (Multi-View treats "Standby" as filler) and stay out of sports.
        self.assertEqual((before["title"], before["category"]), ("Miami Heat Standby", ""))
        self.assertIn("Sacramento Kings at Miami Heat", before["desc"])
        self.assertEqual((after["title"], after["category"]), ("Miami Heat Standby", ""))

    def test_without_a_name_the_title_is_unchanged_but_still_sports(self):
        _, game, _ = self._blocks(_team("", self.GAME_START, self.GAME_STOP))
        self.assertEqual((game["title"], game["category"]), ("Miami Heat Scheduled Event", "Sports"))

    def test_the_xmltv_output_carries_title_and_category(self):
        lines = epg._programme_xml_lines("nba_mia", self._blocks(
            _team("Kings at Heat & Co <live>", self.GAME_START, self.GAME_STOP)))
        text = "\n".join(lines)
        self.assertIn("<title>Kings at Heat &amp; Co &lt;live&gt;</title>", text)
        self.assertEqual(text.count("<category>Sports</category>"), 1)

    def test_now_next_names_the_game(self):
        now = datetime.now(timezone.utc)
        upcoming = _team("Sacramento Kings at Miami Heat", now + timedelta(hours=1), now + timedelta(hours=4))
        live = _team("Sacramento Kings at Miami Heat", now - timedelta(hours=1), now + timedelta(hours=2))
        self.assertEqual(epg.now_next_for_channel("nba_mia", upcoming),
                         {"now": "Miami Heat Standby", "next": "Sacramento Kings at Miami Heat"})
        self.assertEqual(epg.now_next_for_channel("nba_mia", live),
                         {"now": "Sacramento Kings at Miami Heat", "next": "Miami Heat Standby"})


class ScheduleRefreshTests(unittest.TestCase):
    GAME = datetime(2026, 12, 21, 0, 30, tzinfo=timezone.utc)

    def setUp(self):
        self.saved = dict(state.stream_state)
        self.addCleanup(self._restore)

    def _restore(self):
        state.stream_state.clear()
        state.stream_state.update(self.saved)

    def _refresh(self, schedule_result, name, previous):
        state.stream_state.clear()
        state.stream_state["nba_mia"] = data = state.new_channel_state(
            name="Miami Heat", query="Miami Heat", category="nba", source_id="mia", **previous)
        with patch.object(failover, "master_scrape", AsyncMock(return_value=[])), \
                patch.object(failover, "update_team_meta_async", AsyncMock()), \
                patch.object(failover, "fetch_espn_team_schedule", AsyncMock(return_value=schedule_result)), \
                patch.object(failover, "scheduled_event_name", return_value=name), \
                patch.object(failover, "is_in_season", return_value=True), \
                patch.object(failover.LOGGER, "warning"):
            asyncio.run(failover.trigger_scrape("nba_mia", force=True))
        return data

    def test_a_found_game_sets_the_name(self):
        data = self._refresh((self.GAME, self.GAME + timedelta(hours=3), True), "Bulls at Heat", {})
        self.assertEqual(data["event_name"], "Bulls at Heat")

    def test_a_failed_lookup_keeps_the_previous_game_and_its_name(self):
        previous = {"start_time": xmltv_ts(self.GAME), "stop_time": xmltv_ts(self.GAME + timedelta(hours=3)),
                    "event_name": "Bulls at Heat"}
        data = self._refresh((None, None, False), "", previous)
        self.assertEqual((data["start_time"], data["event_name"]), (previous["start_time"], "Bulls at Heat"))

    def test_no_game_clears_the_name(self):
        previous = {"start_time": xmltv_ts(self.GAME), "stop_time": xmltv_ts(self.GAME + timedelta(hours=3)),
                    "event_name": "Bulls at Heat"}
        data = self._refresh((None, None, True), "", previous)
        self.assertEqual((data["start_time"], data["event_name"]), ("", ""))

    def test_a_new_name_changes_the_guide_signature(self):
        state.stream_state.clear()
        state.stream_state["nba_mia"] = _team("Bulls at Heat", self.GAME, self.GAME + timedelta(hours=3))
        first = alerts._guide_signature()
        state.stream_state["nba_mia"]["event_name"] = "Bulls at Heat (rescheduled)"
        self.assertNotEqual(alerts._guide_signature(), first)


if __name__ == "__main__":
    unittest.main()
