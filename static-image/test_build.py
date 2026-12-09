import io
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
import unittest

from build import extract_site


class StaticSiteTests(unittest.TestCase):
    def test_only_regular_site_files_can_be_extracted(self):
        for name, kind, expected in [
            ("./index.html", tarfile.REGTYPE, True),
            ("../outside", tarfile.REGTYPE, False),
            ("/outside", tarfile.REGTYPE, False),
            ("index.html", tarfile.SYMTYPE, False),
            ("other.html", tarfile.REGTYPE, False),
        ]:
            with self.subTest(name=name, kind=kind), TemporaryDirectory() as work:
                root = Path(work)
                archive = root / "site.tar.gz"
                target = root / "site"
                target.mkdir()
                with tarfile.open(archive, "w:gz") as payload:
                    member = tarfile.TarInfo(name)
                    member.type = kind
                    if kind == tarfile.REGTYPE:
                        member.size = 4
                        payload.addfile(member, io.BytesIO(b"site"))
                    else:
                        member.linkname = "../outside"
                        payload.addfile(member)
                if expected:
                    extract_site(archive, target)
                    self.assertEqual((target / "index.html").read_bytes(), b"site")
                else:
                    with self.assertRaises(ValueError):
                        extract_site(archive, target)
                self.assertFalse((root / "outside").exists())
