"""After a guide refresh Jellyball refreshes Jellyfin once more when Jellyfin's
one-hour cache of the XMLTV file has expired, because a Refresh Guide inside
that hour re-reads the cached file and new channels stay empty."""

import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import alerts


class XmltvFollowUpTests(unittest.TestCase):
    def setUp(self):
        alerts._XMLTV_FOLLOW_UP["task"] = None
        self.addCleanup(alerts._XMLTV_FOLLOW_UP.update, {"task": None})

    def _run(self, results, delay=0.05, triggers=1, wait=0.2):
        refresh = AsyncMock(side_effect=[SimpleNamespace(ok=ok) for ok in results])

        async def go():
            returned = [await alerts.trigger_jellyfin_refresh() for _ in range(triggers)]
            await asyncio.sleep(wait)
            return returned

        with patch.object(alerts, "refresh_jellyfin_guide", refresh), \
                patch.object(alerts, "JELLYFIN_XMLTV_FOLLOW_UP_SECONDS", delay), \
                patch.object(alerts.LOGGER, "info"):
            returned = asyncio.run(go())
        return returned, refresh.await_count

    def test_a_successful_refresh_is_followed_by_one_more_after_the_cache_expired(self):
        returned, calls = self._run([True, True])
        self.assertEqual(returned, [True])
        self.assertEqual(calls, 2)

    def test_refreshes_before_the_follow_up_share_it_and_it_schedules_nothing(self):
        returned, calls = self._run([True, True, True, True, True], triggers=3, wait=0.3)
        self.assertEqual(returned, [True, True, True])
        self.assertEqual(calls, 4)  # three triggers + one follow-up, never a second one

    def test_the_follow_up_waits_for_the_cache_to_expire(self):
        _, calls = self._run([True, True], delay=5.0, wait=0.1)
        self.assertEqual(calls, 1)

    def test_a_failed_refresh_schedules_nothing(self):
        returned, calls = self._run([False])
        self.assertEqual((returned, calls), ([False], 1))

    def test_zero_turns_it_off(self):
        _, calls = self._run([True], delay=0.0)
        self.assertEqual(calls, 1)

    def test_a_task_from_a_finished_event_loop_does_not_block_a_new_one(self):
        self._run([True], delay=5.0, wait=0.0)  # leaves a never-run task of a closed loop
        _, calls = self._run([True, True])
        self.assertEqual(calls, 2)


if __name__ == "__main__":
    unittest.main()
