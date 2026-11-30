"""tools/validate.py: a good set passes, and each rule of POLICY.md and docs/manifest.md fails a set that breaks it."""
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("validate", ROOT / "tools" / "validate.py")
validate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validate)
SCHEMA = json.loads((ROOT / "schema" / "manifest-v1.schema.json").read_text(encoding="utf-8"))
COMMIT = "4eee2b73c158ad4a78b67812dd7dc13de1cb6890"
RUN = "https://github.com/divengine/divide/actions/runs/1"


def manifest(**over):
    m = {
        "manifest_version": 1, "set": "2026-11-29-4eee2b7-acceptance-linux", "project": "divide",
        "suite": "acceptance-linux",
        "subject": {"repository": "divengine/divide", "commit": COMMIT, "ref": "main"},
        "catalogue": {"repository": "divengine/divide", "path": "docs/acceptance-catalogue.md", "commit": COMMIT},
        "execution": {"kind": "github-actions", "repository": "divengine/divide", "workflow": "tests", "run_id": 1,
                      "run_attempt": 1, "url": RUN,
                      "jobs": [{"name": "Acceptance journeys (Linux)", "result": "success", "url": RUN + "/job/2"}]},
        "started_at": "2026-11-29T20:30:00Z", "finished_at": "2026-11-29T20:31:00Z", "result": "passed",
        "cases": [{"id": "AT-010", "title": "Run the generator", "result": "passed", "files": ["logs/run.txt"]}],
        "files": [],
    }
    m.update(over)
    return m


class Sets(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "projects" / "divide" / "sets" / "2026-11-29-4eee2b7-acceptance-linux"
        (self.folder / "logs").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, m=None, text="tests/test_x.py::test_a PASSED\n", listed=True):
        data = text.encode("utf-8")
        (self.folder / "logs" / "run.txt").write_bytes(data)
        m = m or manifest()
        if listed and not m["files"]:
            m["files"] = [{"path": "logs/run.txt", "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                           "media_type": "text/plain"}]
        (self.folder / "manifest.json").write_text(json.dumps(m, indent=2), encoding="utf-8")

    def problems(self):
        return validate.check_set(self.folder, SCHEMA)

    def assertFails(self, needle):
        found = self.problems()
        self.assertTrue(any(needle in p for p in found), found)

    def test_a_good_set_passes(self):
        self.write()
        self.assertEqual(self.problems(), [])

    def test_the_schema_is_applied(self):
        self.write(manifest(subject={"repository": "divengine/divide", "commit": "abc"}))
        self.assertFails("subject.commit")
        self.write(manifest(extra=1))
        self.assertFails("unknown field extra")
        self.write(manifest(cases=[{"id": "at-10", "title": "x", "result": "passed", "files": []}]))
        self.assertFails("cases[0].id")

    def test_an_execution_is_a_github_run_or_a_described_local_one(self):
        self.write(manifest(execution={"kind": "github-actions", "url": "https://example.com/run"}))
        self.assertFails("execution")
        self.write(manifest(execution={"kind": "local", "description": "A run on a laptop, Python 3.12."}))
        self.assertEqual(self.problems(), [])

    def test_the_folder_and_the_manifest_agree(self):
        self.write(manifest(set="2026-11-29-4eee2b7-other"))
        self.assertFails("is not the folder's name")
        self.write(manifest(subject={"repository": "divengine/divide", "commit": "f" * 40}))
        self.assertFails("commit7")

    def test_every_file_is_listed_with_its_hash_and_size(self):
        self.write(listed=False)
        self.assertFails("on disk but not in the manifest")
        self.write()
        (self.folder / "logs" / "run.txt").write_text("changed\n", encoding="utf-8")
        self.assertFails("SHA-256")
        self.assertFails("bytes, the manifest says")

    def test_a_case_file_must_be_listed_and_the_result_must_agree(self):
        self.write(manifest(cases=[{"id": "AT-010", "title": "x", "result": "passed", "files": ["logs/other.txt"]}]))
        self.assertFails("is not in files")
        self.write(manifest(cases=[{"id": "AT-010", "title": "x", "result": "failed", "files": []}]))
        self.assertFails("but the cases say 'failed'")

    def test_content_that_is_never_published_is_refused(self):
        for text, what in [("contact: someone@example.org\n", "e-mail"),
                           ("token = ghp_" + "a" * 36 + "\n", "GitHub token"),
                           ("-----BEGIN RSA PRIVATE KEY-----\n", "private key"),
                           ("/home/alice/project/x.py\n", "home folder"),
                           ("see https://intranet.example.net/ticket/1\n", "a link to intranet.example.net"),
                           ("one " + chr(0x2014) + " two\n", "em dash")]:
            with self.subTest(what=what):
                self.write(text=text)
                self.assertFails(what)

    def test_ci_runner_paths_and_github_links_are_fine(self):
        self.write(text="/home/runner/work/divide/x.py\nhttps://github.com/divengine/divide\n")
        self.assertEqual(self.problems(), [])

    def svg(self, body: str, media_type: str = "image/svg+xml") -> None:
        data = body.encode("utf-8")
        (self.folder / "screens").mkdir(exist_ok=True)
        (self.folder / "screens" / "01-opened.svg").write_bytes(data)
        self.write()
        m = json.loads((self.folder / "manifest.json").read_text(encoding="utf-8"))
        m["files"].append({"path": "screens/01-opened.svg", "sha256": hashlib.sha256(data).hexdigest(),
                           "bytes": len(data), "media_type": media_type})
        (self.folder / "manifest.json").write_text(json.dumps(m, indent=2), encoding="utf-8")

    def test_a_terminal_screenshot_keeps_only_its_own_standard_references(self):
        textual = ('<svg xmlns="http://www.w3.org/2000/svg"><style>@font-face {src: '
                   'url("https://cdnjs.cloudflare.com/ajax/libs/firacode/6.2.0/woff2/FiraCode-Regular.woff2")}</style>'
                   '<a href="https://www.textualize.io">Textual</a><text>http://127.0.0.1:50495/</text></svg>')
        self.svg(textual)
        self.assertEqual(self.problems(), [])
        self.svg(textual, media_type="text/plain")                     # the same links outside an SVG: refused
        self.assertFails("a link to cdnjs.cloudflare.com")
        self.svg(textual.replace("firacode/6.2.0", "other/1.0"))     # another file of that host: refused
        self.assertFails("a link to cdnjs.cloudflare.com")
        self.svg(textual.replace("https://www.textualize.io", "https://tracker.example.com/x"))
        self.assertFails("a link to tracker.example.com")
        for other in ("firacode/6.2.0/woff2/Other.woff2", "firacode/9.9.9/woff2/FiraCode-Regular.woff2",
                      "firacode/6.2.0/woff2/FiraCode-Regular.woff2?x=1"):
            self.svg(textual.replace("firacode/6.2.0/woff2/FiraCode-Regular.woff2", other))
            self.assertFails("a link to cdnjs.cloudflare.com")   # only the exact files Textual names
        self.svg(textual.replace("http://www.w3.org/2000/svg", "http://www.w3.org/other"))
        self.assertFails("a link to www.w3.org")
        self.svg(textual.replace("https://www.textualize.io", "https://www.textualize.io/blog"))
        self.assertFails("a link to www.textualize.io")

    def test_a_symbolic_link_is_refused(self):
        self.write()
        (self.folder / "logs" / "link.txt").symlink_to("/etc/hostname")
        self.assertFails("logs/link.txt")


class Repository(unittest.TestCase):
    def test_the_repository_passes(self):
        self.assertEqual(validate.main([]), 0)

    def test_the_documents_have_no_em_dash(self):
        self.assertEqual(validate.check_documents(), [])


if __name__ == "__main__":
    unittest.main()
