"""swap_partition_001 must accept quoted UUIDs in fstab (issue #116)."""
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from tasks.swap import CreateSwapPartitionTask

UUID = "21a47259-f122-426c-ab6e-15201de820c7"
DEV = "/dev/loop3p1"


def _res(out="", ok=True):
    return SimpleNamespace(success=ok, stdout=out, stderr="", returncode=0 if ok else 1)


def _run(fstab_line):
    def fake(cmd, timeout=None):
        if cmd[0] == "swapon":
            return _res(f"NAME SIZE\n{DEV} 400M\n")
        if cmd[0] == "blkid" and cmd[1] == "-U":
            return _res(DEV + "\n") if cmd[2] == UUID else _res("", ok=False)
        if cmd[0] == "blkid":
            return _res(f'{DEV}: UUID="{UUID}" TYPE="swap"\n')
        if cmd[0] == "cat":
            return _res(fstab_line + "\n")
        return _res("", ok=False)

    task = CreateSwapPartitionTask().generate(loop_device="/dev/loop3", device=DEV)
    with patch("tasks.swap.execute_safe", side_effect=fake):
        return task.validate()


@pytest.mark.parametrize("first", [f"UUID={UUID}", f'UUID="{UUID}"', f"UUID='{UUID}'"])
def test_uuid_quoting_accepted(first):
    assert _run(f"{first} none swap defaults,nofail 0 0").passed


def test_wrong_uuid_still_rejected():
    r = _run('UUID="deadbeef" none swap defaults 0 0')
    assert not [c for c in r.checks if c.name == "fstab_entry"][0].passed
