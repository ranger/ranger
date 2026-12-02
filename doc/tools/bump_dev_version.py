#!/usr/bin/env python
"""Bump ranger/__init__.py to '<X.Y.Z>.post0.dev0' after a vX.Y.Z release tag."""
from __future__ import (absolute_import, division, print_function, unicode_literals)

import io
import os
import re
import sys

from packaging.version import InvalidVersion, Version

VER_RE = re.compile(r"^__version__ = '([^']+)'$", re.MULTILINE)


def next_dev_version(tag, current):
    try:
        tag_ver = Version(tag)
    except InvalidVersion:
        return current
    if tag_ver.is_prerelease or tag_ver.is_devrelease or tag_ver.is_postrelease:
        return current
    candidate = Version("{0}.post0.dev0".format(tag_ver))
    return str(candidate) if candidate > Version(current) else current


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    init_path = args[1] if len(args) > 1 else "ranger/__init__.py"
    with io.open(init_path, "r", encoding="utf-8") as fobj:
        content = fobj.read()
    current = VER_RE.search(content).group(1)
    next_dev = next_dev_version(args[0], current)
    if next_dev != current:
        with io.open(init_path, "w", encoding="utf-8") as fobj:
            fobj.write(VER_RE.sub("__version__ = '{0}'".format(next_dev), content, count=1))
        if os.environ.get("GITHUB_OUTPUT"):
            with io.open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
                out.write("changed=true\ntag={0}\nnext_dev={1}\n".format(args[0], next_dev))
    return 0


if __name__ == "__main__":
    sys.exit(main())
