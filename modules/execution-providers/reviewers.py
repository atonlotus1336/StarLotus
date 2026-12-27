"""Content-addressed reviewer instructions. Never load executable callbacks."""
from hashlib import sha256
import os
from pathlib import Path
import re
import tempfile


class ReviewerCache:
    def __init__(self, folder, pins):
        self.folder = Path(folder).absolute()
        self.pins = dict(pins)
        if not self.pins or not all(re.fullmatch("[a-z][a-z0-9_-]{0,63}", name)
                                    and re.fullmatch("[0-9a-f]{64}", digest)
                                    for name, digest in self.pins.items()):
            raise ValueError("Use a trusted reviewer catalog with pinned digests")

    def _path(self, name):
        if self.folder.resolve(strict=True) != self.folder or not self.folder.is_dir():
            raise ValueError("Use a direct cache directory")
        path = self.folder / (self.pins[name] + ".md")
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
            raise ValueError("Indirect cache entry")
        return path

    def _verify(self, name, data):
        if type(data) is not bytes or sha256(data).hexdigest() != self.pins[name]:
            raise ValueError("Reviewer digest mismatch")
        text = data.decode("utf8")
        if not text.strip():
            raise ValueError("Empty reviewer")
        return text

    def install(self, name, data):
        self._verify(name, data)
        path = self._path(name)
        with tempfile.NamedTemporaryFile(dir=self.folder, delete=False) as f:
            temp = Path(f.name)
            try:
                f.write(data)
                f.close()
                os.replace(temp, path)
            finally:
                temp.unlink(missing_ok=True)

    def read(self, name):
        return self._verify(name, self._path(name).read_bytes())

    def require(self, name):
        def allows(offer):
            if offer["provider"] != "herdr":
                return True
            try:
                self.read(name)
                return True
            except (OSError, ValueError, KeyError):
                return False
        return allows
