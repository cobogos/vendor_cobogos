# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
import pathlib
import sys
import unittest
import xml.etree.ElementTree as xml

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import assemble  # noqa: E402

HOME = {"package": "org.example", "privileged": {"P": "why"}, "signature": {"S": "why"}, "granted": {"G": "why"}}


class Assemble(unittest.TestCase):
    def test_each_kind_of_permission_goes_to_its_own_list(self):
        tree = xml.fromstring(assemble.allowlist(HOME).encode())
        self.assertEqual({group.tag: [p.get("name") for p in group] for group in tree}, {"privapp-permissions": ["P"], "signature-permissions": ["S"]})
        grants = xml.fromstring(assemble.default_grants(HOME).encode())
        self.assertEqual([p.get("name") for p in grants.iter("permission")], ["G"])

    def test_a_permission_left_undeclared_is_found(self):
        self.assertEqual(assemble.undeclared(HOME, ["P", "X", "INTERNET"], ["P", "S", "X"]), ["X"])

    def test_no_font_family_is_named_twice_and_every_one_is_brise(self):
        families = list(xml.fromstring(assemble.fonts().encode()))
        names = [family.get("name") for family in families]
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(all(font.text.startswith("SourceSans3-") for family in families for font in family))

    def test_the_package_of_an_overlay_is_the_one_home_turns_on(self):
        manifest = xml.fromstring(assemble.overlay("accent_mata")["AndroidManifest.xml"].encode())
        self.assertEqual(manifest.get("package"), "org.cobogos.overlay.framework.accent_mata")
        self.assertIn('name: "CobogosFrameworkOverlayAccentMata"', assemble.overlay("accent_mata")["Android.bp"])


if __name__ == "__main__":
    unittest.main()
