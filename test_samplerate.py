#!/usr/bin/env python3
"""
Tests for XmlProfile.samplerate().

Current profiles carry the rate as "sampleRate", older ones as "samplerate".
samplerate() used to read only the old key, so it returned 48000 for every
current profile, the 96 kHz DSP add-on profiles included, and filters were
designed for the wrong rate.
"""

import os
import sys
import unittest
from collections import OrderedDict

import xmltodict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

import hifiberrydsp  # noqa: E402
hifiberrydsp._called_from_test = True

from hifiberrydsp.parser.xmlprofile import XmlProfile  # noqa: E402


def profile_with(metadata):
    xml = ('<?xml version="1.0" standalone="no"?>'
           '<ROM IC="ADAU1451" IC_Address="1" Address_byte_length="2"><beometa>'
           '<metadata type="profileName">Test</metadata>'
           + metadata +
           '</beometa></ROM>')
    profile = XmlProfile()
    # Set doc directly: update() expects program data this fixture omits.
    profile.doc = xmltodict.parse(xml, dict_constructor=OrderedDict)
    return profile


class TestSamplerate(unittest.TestCase):

    def test_current_key(self):
        profile = profile_with('<metadata type="sampleRate">96000</metadata>')
        self.assertEqual(profile.samplerate(), 96000)

    def test_older_key(self):
        profile = profile_with('<metadata type="samplerate">192000</metadata>')
        self.assertEqual(profile.samplerate(), 192000)

    def test_without_a_rate(self):
        self.assertEqual(profile_with('').samplerate(), 48000)

    def test_unreadable_rate(self):
        profile = profile_with('<metadata type="sampleRate">fast</metadata>')
        self.assertEqual(profile.samplerate(), 48000)


if __name__ == "__main__":
    unittest.main()
