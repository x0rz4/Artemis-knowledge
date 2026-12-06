import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import validate  # noqa: E402


def write_entry(root, rel, obj):
    p = os.path.join(root, "entries", rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)
    return p


GOOD = {
    "id": "x-1", "title": "t", "description": "d", "detail": "det",
    "layer": "general", "quality": 0.5,
}


class ValidateTest(unittest.TestCase):
    def check(self, entries):
        root = tempfile.mkdtemp()
        ids = set()
        errors = []
        for i, e in enumerate(entries):
            p = write_entry(root, f"g/e{i}.json", e)
            validate.check_entry(p, e, ids, errors)
        return errors

    def test_good(self):
        self.assertEqual(self.check([GOOD]), [])

    def test_missing_field(self):
        e = dict(GOOD); e.pop("title")
        self.assertTrue(any("title" in x for x in self.check([e])))

    def test_bad_layer(self):
        e = dict(GOOD); e["layer"] = "bogus"
        self.assertTrue(any("layer" in x for x in self.check([e])))

    def test_public_ip(self):
        e = dict(GOOD); e["detail"] = "target 8.8.8.8"
        self.assertTrue(any("公网 IP" in x for x in self.check([e])))

    def test_secret(self):
        e = dict(GOOD); e["commands"] = ["curl -H 'token=abcdef0123456789abcdef'"]
        self.assertTrue(any("凭据" in x for x in self.check([e])))

    def test_dup_id(self):
        self.assertTrue(any("重复" in x for x in self.check([GOOD, dict(GOOD)])))


if __name__ == "__main__":
    unittest.main()
