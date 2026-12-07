# This file is part of ranger, the console file manager.
# License: GNU GPL version 3, see the file "AUTHORS" for details.

"""A console file manager with VI key bindings.

It provides a minimalistic and nice curses interface with a view on the
directory hierarchy.  The secondary task of ranger is to figure out which
program you want to use to open your files with.
"""

from __future__ import (absolute_import, division, print_function)

import os
from sys import version_info


# Version helper
def version_helper():
    if 'dev' not in __version__:
        return 'ranger {0}'.format(__version__)
    import subprocess
    try:
        with subprocess.Popen(
            ["git", "rev-parse", "--short", "HEAD"],
            universal_newlines=True,
            cwd=RANGERDIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as git_rev:
            (git_hash, _) = git_rev.communicate()
        if git_rev.returncode == 0 and git_hash.strip():
            return 'ranger {0}+g{1}'.format(__version__, git_hash.strip())
    except (OSError, subprocess.CalledProcessError, AttributeError):
        pass
    return 'ranger {0}'.format(__version__)


# Information
__license__ = 'GPL3'
__version__ = '1.9.4.post0.dev0'
__author__ = __maintainer__ = 'Roman Zimbelmann'
__email__ = 'hut@hut.pm'

# Constants
RANGERDIR = os.path.dirname(__file__)
TICKS_BEFORE_COLLECTING_GARBAGE = 100
TIME_BEFORE_FILE_BECOMES_GARBAGE = 1200
MAX_RESTORABLE_TABS = 3
MACRO_DELIMITER = '%'
MACRO_DELIMITER_ESC = '%%'
DEFAULT_PAGER = 'less'
USAGE = '%prog [options] [path]'
VERSION = version_helper()
PY3 = version_info[0] >= 3

# These variables are ignored if the corresponding
# XDG environment variable is non-empty and absolute
CACHEDIR = os.path.expanduser('~/.cache/ranger')
CONFDIR = os.path.expanduser('~/.config/ranger')
DATADIR = os.path.expanduser('~/.local/share/ranger')

args = None  # pylint: disable=invalid-name

from ranger.core.main import main  # NOQA pylint: disable=wrong-import-position
