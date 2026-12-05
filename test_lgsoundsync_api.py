#!/usr/bin/env python3
"""
Tests for GET and POST /lgsoundsync, which switch LG Sound Sync on and off
while sigmatcpserver is running.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

import hifiberrydsp  # noqa: E402
hifiberrydsp._called_from_test = True

from hifiberrydsp.api import restapi  # noqa: E402
from hifiberrydsp.lg.soundsync import SoundSync  # noqa: E402
from hifiberrydsp.server.sigmatcp import SigmaTCPHandler  # noqa: E402

# SPDIF status registers of an LG TV set to 50 %
LG_VOLUME_50 = b'\x00\x13\x2f\x04\x8a'
VOLUME_REGISTER = 100


class FakeSpi:

    def __init__(self):
        self.written_addresses = []

    def read(self, address, length):
        return LG_VOLUME_50

    def write(self, address, data):
        self.written_addresses.append(address)


class TestLgSoundSyncApi(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.state_file = os.path.join(directory.name, "lgsoundsync.json")
        self.addCleanup(setattr, SigmaTCPHandler, "lgsoundsync",
                        SigmaTCPHandler.lgsoundsync)
        self.client = restapi.app.test_client()

    def start_sound_sync(self, enabled_by_default=False,
                         volume_register=VOLUME_REGISTER):
        sound_sync = SoundSync(enabled_by_default, self.state_file)
        sound_sync.spi = FakeSpi()
        sound_sync.set_registers(volume_register, None)
        SigmaTCPHandler.lgsoundsync = sound_sync
        return sound_sync

    def status(self):
        return self.client.get('/lgsoundsync').get_json()

    def switch(self, enabled):
        return self.client.post('/lgsoundsync', json={"enabled": enabled})

    def test_tv_volume_is_applied_only_while_switched_on(self):
        sound_sync = self.start_sound_sync()
        self.assertFalse(sound_sync.update_volume())

        response = self.switch(True)

        self.assertEqual(response.get_json(), {"enabled": True, "supported": True})
        self.assertTrue(sound_sync.update_volume())

        self.switch(False)

        self.assertFalse(sound_sync.update_volume())
        self.assertEqual(sound_sync.spi.written_addresses, [VOLUME_REGISTER])

    def test_saved_choice_wins_over_the_command_line_flag_after_a_restart(self):
        self.start_sound_sync(enabled_by_default=True)
        self.switch(False)

        self.start_sound_sync(enabled_by_default=True)

        self.assertFalse(self.status()["enabled"])

    def test_choice_can_be_saved_before_the_state_directory_exists(self):
        self.state_file = os.path.join(os.path.dirname(self.state_file),
                                       "hifiberry", "lgsoundsync.json")
        self.start_sound_sync()

        self.assertEqual(self.switch(True).status_code, 200)
        self.start_sound_sync()

        self.assertTrue(self.status()["enabled"])

    def test_command_line_flag_applies_until_something_is_saved(self):
        self.start_sound_sync(enabled_by_default=True)

        self.assertTrue(self.status()["enabled"])

    def test_profile_without_a_volume_register_is_unsupported(self):
        self.start_sound_sync(volume_register=None)

        self.assertFalse(self.status()["supported"])

    def test_request_without_a_boolean_changes_nothing(self):
        self.start_sound_sync()

        response = self.client.post('/lgsoundsync', json={"enabled": "yes"})

        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.status()["enabled"])


if __name__ == '__main__':
    unittest.main()
