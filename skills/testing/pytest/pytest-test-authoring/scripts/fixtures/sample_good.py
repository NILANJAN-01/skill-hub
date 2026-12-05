import pytest


@pytest.fixture
def prices():
    return [10.0, 5.5]


@pytest.mark.parametrize(("tax", "expected"), [(0.1, 17.05), (0.2, 18.6)], ids=["ten", "twenty"])
def test_sum_with_tax(prices, tax, expected):
    assert round(sum(prices) * (1 + tax), 2) == pytest.approx(expected)


def test_rejects_text():
    with pytest.raises(ValueError, match="invalid"):
        int("x")


@pytest.mark.skipif(False, reason="needs a network")
def test_with_helper():
    assert_positive(1)


@pytest.mark.skip("moved to the integration suite")
def test_moved():
    assert True


class TestOutput:
    def test_lines(self, capsys):
        print("hello")
        self.check_output(capsys)

    def check_output(self, capsys):
        assert capsys.readouterr().out == "hello\n"


def assert_positive(value):
    assert value > 0
