# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Serge Rabyking
import unittest

import archetypa


class PackageTest(unittest.TestCase):
    def test_version(self):
        self.assertRegex(archetypa.__version__, r"^\d+\.\d+\.\d+$")


if __name__ == "__main__":
    unittest.main()
