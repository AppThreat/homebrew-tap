import datetime
import unittest

import update_formulas as tap

NOW = datetime.datetime(2026, 1, 10, tzinfo=datetime.timezone.utc)
OLD, NEW = "a" * 64, "b" * 64
BASE = "https://github.com/AppThreat/tool/releases/download"


def formula(version="1.0.0", sha256=f'"{OLD}"'):
    return f'''class Tool < Formula
  homepage "https://github.com/AppThreat/tool"
  version "{version}"
  on_macos do
    url "{BASE}/v#{{version}}/tool-#{{version}}-mac"
    sha256 {sha256}
  end
end
'''


def release(version="1.1.0", sha256=NEW, published="2026-01-01T00:00:00Z", names=None):
    names = [f"tool-{version}-mac"] if names is None else names
    return {
        "tag_name": f"v{version}",
        "published_at": published,
        "assets": [
            {"name": n, "digest": f"sha256:{sha256}", "browser_download_url": f"{BASE}/v{version}/{n}"}
            for n in names
        ],
    }


def no_network(url):
    raise AssertionError(url)


def update(text, new, fetch=no_network):
    return tap.updated(text, new, NOW, fetch)


class Updated(unittest.TestCase):
    def test_a_new_release_changes_the_version_and_the_checksum(self):
        self.assertEqual(update(formula(), release()), (formula("1.1.0", f'"{NEW}"'), "1.1.0"))

    def test_versions_are_compared_as_numbers(self):
        self.assertEqual(update(formula("1.9.0"), release("1.10.0"))[1], "1.10.0")

    def test_the_latest_release_changes_nothing(self):
        self.assertEqual(update(formula(), release("1.0.0", OLD))[0], formula())

    def test_a_missing_checksum_is_filled_in(self):
        text = formula(sha256=":no_check # until the release")
        self.assertEqual(update(text, release("1.0.0"))[0], formula(sha256=f'"{NEW}"'))

    def test_an_older_release_is_not_taken(self):
        with self.assertRaises(tap.NotYet):
            update(formula("1.2.0"), release())

    def test_a_file_that_was_replaced_is_not_taken(self):
        with self.assertRaisesRegex(tap.Problem, "replaced"):
            update(formula(), release("1.0.0"))

    def test_a_missing_file_is_waited_for_on_the_first_day_only(self):
        with self.assertRaises(tap.NotYet):
            update(formula(), release(names=[], published="2026-01-09T12:00:00Z"))
        with self.assertRaises(tap.Problem):
            update(formula(), release(names=[]))

    def test_the_sidecar_has_to_match(self):
        new = release(names=["tool-1.1.0-mac", "tool-1.1.0-mac.sha256"])
        self.assertEqual(update(formula(), new, lambda url: f"{NEW}  tool")[1], "1.1.0")
        for wrong in (OLD, ""):
            with self.assertRaisesRegex(tap.Problem, "does not match"):
                update(formula(), new, lambda url, wrong=wrong: wrong)

    def test_what_is_not_understood_is_left_alone(self):
        with self.assertRaises(tap.Problem):
            update(formula(), release("1.1.0-rc.1"))
        with self.assertRaises(tap.Problem):
            update(formula() + f'\n  sha256 "{OLD}"\n', release())


if __name__ == "__main__":
    unittest.main()
