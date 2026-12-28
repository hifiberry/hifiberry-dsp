"""The dB range of the ALSA volume control has to match what the DSP applies."""
import sys
import unittest
from unittest import mock

sys.path.insert(0, "src")

from hifiberrydsp.alsa import alsasync
from hifiberrydsp.filtering.volume import amplification2decibel, \
    percent2amplification


class FakeMixer:
    pass


class TestAlsaVolumeRange(unittest.TestCase):

    def test_range_matches_dsp(self):
        span = alsasync.VOLUME_DB_MAX - alsasync.VOLUME_DB_MIN
        for percent in range(1, 101):
            reported = (alsasync.VOLUME_DB_MIN + span * percent / 100) / 100
            applied = amplification2decibel(percent2amplification(percent))
            self.assertAlmostEqual(reported, applied, delta=0.05)

    def test_new_control_uses_range(self):
        state = alsasync.alsa_state("DSPVolume")
        self.assertIn("tlv '0000000400000008ffffe89000000000'", state)
        self.assertIn("name DSPVolume", state)
        self.assertNotIn("%", state)

    def set_existing_control(self, **kwargs):
        sync = alsasync.AlsaSync()

        def get_dsp_mixer(name):
            sync.mixerdevice = "hw:1"
            return FakeMixer()

        with mock.patch.dict(sys.modules, {"alsaaudio": mock.Mock()}), \
                mock.patch.object(sync, "get_dsp_mixer", get_dsp_mixer), \
                mock.patch.object(alsasync, "write_volume_tlv",
                                  **kwargs) as write:
            result = sync.set_alsa_control("DSPVolume")
        write.assert_called_once_with("hw:1", "DSPVolume")
        return result

    def test_existing_control_is_updated(self):
        self.assertTrue(self.set_existing_control())

    def test_failed_update_keeps_control(self):
        self.assertTrue(self.set_existing_control(side_effect=OSError("no")))


if __name__ == "__main__":
    unittest.main()
