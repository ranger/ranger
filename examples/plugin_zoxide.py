# This file is part of ranger, the console file manager.
# License: GNU GPL version 3, see the file "AUTHORS" for details.

"""
Plugin for zoxide integration (smart `cd` replacement).

Automatically updates the zoxide database on directory change and provides
`:zoxide` (`:zox`) and `:zoxide_interactive` (`:zoxi`) commands.

Requirements:
    - zoxide (required for database tracking and `:zoxide` / `:zox`)
    - fzf (optional, required only for interactive `:zoxide_interactive` / `:zoxi`)

Installation:
    Copy or symlink this file to `~/.config/ranger/plugins/plugin_zoxide.py`.

Optional keybindings for your rc.conf:
    map cz console zox%space
    map gz zoxi
"""

from __future__ import (absolute_import, division, print_function)

import shutil
import subprocess

import ranger.api  # pylint: disable=import-error
from ranger.api.commands import Command  # pylint: disable=import-error

old_hook_init = ranger.api.hook_init


def hook_init(fm):
    if shutil.which("zoxide"):
        def _zoxide_add(signal):
            if signal.new and signal.new.path:
                subprocess.Popen(  # pylint: disable=consider-using-with
                    ["zoxide", "add", "--", signal.new.path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )

        fm.signal_bind("cd", _zoxide_add)

    return old_hook_init(fm)


ranger.api.hook_init = hook_init


class zoxide(Command):  # pylint: disable=invalid-name
    """
    :zoxide <query>

    Jump to a directory using the zoxide frecency database.
    """

    def execute(self):
        if not shutil.which("zoxide"):
            self.fm.notify("zoxide is not installed!", bad=True)
            return

        query = self.args[1:]
        if not query:
            self.fm.cd(self.fm.home_path)
            return

        cmd = ["zoxide", "query", "--exclude", self.fm.thisdir.path, "--"] + query
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)

        if res.returncode == 0 and res.stdout.strip():
            self.fm.cd(res.stdout.strip())
        else:
            self.fm.notify("zoxide: no match found for {0}".format(" ".join(query)), bad=True)

    def tab(self, _tabnum):
        if not shutil.which("zoxide"):
            return None

        query = self.args[1:]
        cmd = ["zoxide", "query", "--list", "--"] + query
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)

        if res.returncode != 0 or not res.stdout:
            return None

        paths = res.stdout.strip().splitlines()
        return ("{0} {1}".format(self.args[0], path) for path in paths)


class zoxide_interactive(Command):  # pylint: disable=invalid-name
    """
    :zoxide_interactive [query]

    Interactively select a directory from the zoxide database using fzf.
    """

    def execute(self):
        if not shutil.which("zoxide"):
            self.fm.notify("zoxide is not installed!", bad=True)
            return
        if not shutil.which("fzf"):
            self.fm.notify("fzf is required for interactive zoxide search!", bad=True)
            return

        cmd = ["zoxide", "query", "-i", "--"] + self.args[1:]
        res = self.fm.execute_command(cmd, universal_newlines=True, stdout=subprocess.PIPE)
        stdout, _ = res.communicate()

        if res.returncode == 0 and stdout.strip():
            self.fm.cd(stdout.strip())


class zox(zoxide):  # pylint: disable=invalid-name
    """Alias for :zoxide."""


class zoxi(zoxide_interactive):  # pylint: disable=invalid-name
    """Alias for :zoxide_interactive."""
