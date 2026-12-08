import re
import unittest
from pathlib import Path

import faith


class ContributorNotesTests(unittest.TestCase):
    def test_notes_have_matching_temple_id_and_publication_state(self):
        root = Path(faith.ROOT) / "contributors"
        registered = {row["id"] for row in faith.load()["temples"]}
        for path in root.glob("*/*/README.md"):
            with self.subTest(path=path):
                ident = path.parent.name
                self.assertRegex(ident, r"^[a-z0-9]+(?:-[a-z0-9]+)*_[a-z0-9]+(?:-[a-z0-9]+)*$")
                note = path.read_text(encoding="utf-8")
                self.assertIn(f"- Temple ID: `{ident}`", note)
                status = re.search(r"(?m)^- Temple status: (registered|candidate)\b", note)
                self.assertIsNotNone(status)
                if status.group(1) == "registered":
                    self.assertIn(ident, registered)
                link = re.search(r"(?m)^- Public evidence link: (.+)$", note)
                self.assertIsNotNone(link)
                if link.group(1) == "withheld until review":
                    self.assertNotRegex(note, r"https?://(?:drive|docs)\.google\.com/")
                else:
                    self.assertTrue(faith.public_url(link.group(1)))

    def test_policy_requires_fingerprint(self):
        note = (Path(faith.ROOT) / "contributors" / "README.md").read_text(encoding="utf-8")
        self.assertIn("For every published individual evidence file", note)
        self.assertIn("SHA-256", note)

    def test_profile_relative_temple_links_resolve(self):
        root = Path(faith.ROOT) / "contributors"
        for profile in root.glob("*/README.md"):
            note = profile.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([a-z0-9_-]+/README\.md)\)", note):
                with self.subTest(profile=profile, target=target):
                    self.assertTrue((profile.parent / target).is_file())

