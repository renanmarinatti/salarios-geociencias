import numpy as np

from salarios.analyze import bootstrap_median, h2_verdict, ordered_verdict, overlap

ORDER = ["a", "b", "c"]


def test_overlap_touching_intervals_tie():
    assert overlap((1, 2), (2, 3))
    assert not overlap((1, 2), (2.1, 3))


def test_all_separated_in_order_confirms():
    verdict, pairs = ordered_verdict({"a": (9, 10), "b": (5, 6), "c": (1, 2)}, ORDER)
    assert verdict == "confirmada"
    assert [r for *_, r in pairs] == ["a > b", "a > b", "a > b"]


def test_one_inverted_pair_rejects_even_with_ties():
    verdict, _ = ordered_verdict({"a": (5, 6), "b": (5.5, 7), "c": (8, 9)}, ORDER)
    assert verdict == "rejeitada"


def test_partial_when_some_tie_and_rest_in_order():
    verdict, _ = ordered_verdict({"a": (9, 10), "b": (8, 9.5), "c": (1, 2)}, ORDER)
    assert verdict.startswith("confirmada em parte")


def test_all_tied_is_inconclusive():
    verdict, _ = ordered_verdict({"a": (1, 3), "b": (2, 4), "c": (2.5, 5)}, ORDER)
    assert verdict.startswith("inconclusiva")


def test_bootstrap_is_reproducible_and_brackets_median():
    values = np.arange(1, 101, dtype=float)
    a = bootstrap_median(values, np.random.default_rng(1), 2_000)
    b = bootstrap_median(values, np.random.default_rng(1), 2_000)
    assert np.array_equal(a, b)
    lo, hi = np.percentile(a, [2.5, 97.5])
    assert lo < np.median(values) < hi


def test_h2_verdict():
    base = {"mineracao": (1.5, 1.3, 1.7), "servicos_tecnicos": (1.4, 1.2, 1.6)}
    assert h2_verdict({"petroleo": (2.2, 1.9, 2.5), **base}) == "confirmada"
    assert h2_verdict({"petroleo": (1.0, 0.9, 1.1), **base}) == "rejeitada"
    assert h2_verdict({"petroleo": (1.6, 1.4, 1.9), **base}).startswith("inconclusiva")
