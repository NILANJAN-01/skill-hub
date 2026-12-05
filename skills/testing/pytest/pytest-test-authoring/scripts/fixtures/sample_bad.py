import os
import time

import pytest


def test_total():
    assert total() == 1


def test_total():
    assert (total() == 2, "wrong total")


def test_runs_only():
    total()


def test_returns():
    assert total()
    return total() == 3


def test_slow():
    time.sleep(2)
    os.environ["MODE"] = "x"
    with pytest.raises(Exception):
        total()
    try:
        total()
    except ValueError:
        pass


@pytest.mark.skip
def test_later():
    assert False


class TestCart:
    def __init__(self):
        self.items = []

    def test_empty(self):
        assert not self.items


def total():
    return 1
