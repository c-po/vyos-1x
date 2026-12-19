#!/usr/bin/env python3
#
# Copyright VyOS maintainers and contributors <maintainers@vyos.io>
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 or later as
# published by the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

import unittest

from filecmp import cmp
from tempfile import TemporaryDirectory

from vyos.system import disk
from vyos.system import efi
from vyos.system.image import is_live_boot
from vyos.utils.process import cmdl


class TestEfiBootloader(unittest.TestCase):
    def setUp(self):
        if not efi.is_supported_arch():
            self.skipTest('signed shim is only handled on x86_64')
        if is_live_boot():
            self.skipTest('not an installed system')
        self.esps = efi.esp_partitions(disk.find_persistence_device())
        if not self.esps:
            self.skipTest('no EFI system partition')

    def test_signed_binaries_in_image(self):
        self.assertEqual(efi.missing_signed_binaries(), [])

    def test_esp_matches_running_image(self):
        # The harness installs the image under test, so the ESP must carry
        # exactly the shim and GRUB shipped with it.
        for esp in self.esps:
            with TemporaryDirectory() as mountpoint:
                cmdl(['mount', '-o', 'ro', esp, mountpoint], sudo=True)
                try:
                    for dst, src, always in efi.ESP_FILES:
                        if not always:
                            continue
                        with self.subTest(esp=esp, file=dst):
                            self.assertTrue(cmp(src, f'{mountpoint}/{dst}', shallow=False))
                finally:
                    cmdl(['umount', mountpoint], sudo=True)


if __name__ == '__main__':
    unittest.main(verbosity=2)
