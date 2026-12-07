from __future__ import (absolute_import, division, print_function)

from collections import namedtuple
import os

import pytest

import ranger
from ranger.api.commands import CommandContainer
from ranger.config import commands as ranger_commands
from ranger.container.settings import Settings
from ranger.container.tags import TagsDummy
from ranger.core.fm import FM
from ranger.core.shared import FileManagerAware, SettingsAware
from ranger.core.tab import Tab

_Args = namedtuple("Args", "clean debug")
_Env = namedtuple("Env", "fm home home_file work tilde trashed")


@pytest.fixture(name="env")
def _trash_env(tmpdir, monkeypatch):
    home = tmpdir.mkdir("home")
    home_file = home.ensure("keep.txt")

    work = tmpdir.mkdir("work")
    tilde = work.mkdir("~")

    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(str(work))
    monkeypatch.setattr(ranger, "args", _Args(clean=True, debug=True), raising=False)

    settings = Settings()
    monkeypatch.setattr(SettingsAware, "settings", settings, raising=False)

    fm = FM(ui=object(), tags=TagsDummy(""), paths=[str(work)])
    monkeypatch.setattr(FileManagerAware, "fm", fm, raising=False)
    settings.confirm_on_trash = "never"
    fm.commands = CommandContainer()
    fm.commands.load_commands_from_module(ranger_commands)

    tab = Tab(str(work))
    fm.tabs = {1: tab}
    fm.current_tab = 1
    fm.thistab = tab
    tab.enter_dir(str(work))
    tab.thisdir.load_content_if_outdated(schedule=False)

    trashed = []
    fm.execute_file = lambda files, **kw: trashed.append(([f.path for f in files], kw))

    return _Env(fm, str(home), str(home_file), work, str(tilde), trashed)


def test_group_paths_by_dirname_does_not_expand_tilde(tmpdir, monkeypatch):
    home = str(tmpdir.mkdir("home"))
    work = str(tmpdir.mkdir("work"))
    monkeypatch.setenv("HOME", home)
    monkeypatch.chdir(work)

    assert FM.group_paths_by_dirname(["~", os.path.join(home, "item")]) == {
        work: set(["~"]),
        home: set(["item"]),
    }


@pytest.mark.parametrize("command", [
    "trash %s",
    "trash %f",
    "trash '~'",
    'trash "~"',
    r"trash \~",
    "trash ./~",
    "trash",
])
def test_trash_targets_literal_tilde_not_home(env, command):
    """Regression for #3118: trashing literal `~` via macros or quotes must not target $HOME."""
    env.fm.execute_console(command)
    assert env.trashed == [([env.tilde], {"label": "trash"})]


def test_trash_unquoted_tilde_expands_to_home(env):
    env.fm.execute_console("trash ~")
    assert env.trashed == [([env.home], {"label": "trash"})]


def test_trash_unquoted_tilde_subpath_loads_unvisited_dir(env):
    env.fm.execute_console("trash ~/keep.txt")
    assert env.trashed == [([env.home_file], {"label": "trash"})]


def test_get_filesystem_objects_missing_parent_dir_notifies(env):
    notifications = []
    env.fm.notify = lambda msg, bad=False: notifications.append((msg, bad))

    missing = str(env.work.join("no_such_dir", "missing.txt"))
    assert env.fm.get_filesystem_objects([missing]) is None
    assert notifications == [("Error: No such file or directory: missing.txt", True)]


@pytest.mark.parametrize("line,expected", [
    ("trash ", r"trash \~ "),
    ("delete ", r"delete \~ "),
    ("shell rm ", r"shell rm \~ "),
])
def test_shell_commands_tab_escapes_literal_tilde(env, line, expected):
    cmd = env.fm.commands.get_command(line.split()[0])(line)
    assert cmd.tab(1) == expected


def test_trash_tab_escapes_spaces(env):
    env.work.ensure("my file.txt")
    trash_cls = env.fm.commands.get_command("trash")
    assert trash_cls("trash my").tab(1) == r"trash my\ file.txt"


def test_trash_tab_on_tilde_trashes_literal_tilde(env):
    trash_cls = env.fm.commands.get_command("trash")
    completed = trash_cls("trash ").tab(1)
    assert completed == r"trash \~ "

    env.fm.execute_console(completed)
    assert env.trashed == [([env.tilde], {"label": "trash"})]


def test_trash_tab_completion_nested_paths(env):
    env.work.ensure("my dir", "nested file.txt")
    trash_cls = env.fm.commands.get_command("trash")

    assert trash_cls("trash my").tab(1) == r"trash my\ dir/"
    assert trash_cls(r"trash my\ dir/n").tab(1) == r"trash my\ dir/nested\ file.txt"
    assert trash_cls("trash ~/k").tab(1) == "trash " + env.home_file
    assert trash_cls(r"trash first my\ dir/n").tab(1) == r"trash first my\ dir/nested\ file.txt"
