"""
Tests of a component Cumulative() used as an arithmetic term (#352): a component Cumulative has no value, so it cannot be a term
of an expression; an explicit error is expected instead of an assert without message.
https://github.com/xcsp3team/pycsp3/issues/352
"""

import pytest

from harness import assert_fails

X3 = "x = VarArray(size=3, dom=range(4))\n"
C = "Cumulative(origins=x, lengths=[1, 2, 2], heights=[1, 2, 1])"


@pytest.mark.parametrize("constraint", [C + " + 1 <= 3", "1 + " + C + " <= 3", "x[0] + " + C + " <= 3", "Sum(x) + (" + C + " <= 2) <= 5"],
                         ids=["plus an integer", "integer plus component", "added to a variable", "in a sum"])
def test_cumulative_as_an_arithmetic_term(run, constraint):
    # a component Cumulative has no value: an explicit error is expected, instead of an assert without message
    r = run(X3 + f"satisfy({constraint})")
    assert_fails(r)
    assert "has no value" in r.stdout, r.report()


@pytest.mark.parametrize("constraint", ["-" + C + " <= 3", "Sum(x) + " + C + " <= 5", "2 * " + C + " <= 3", C + " - x[0] <= 3"],
                         ids=["negated", "in a sum without condition", "multiplied by an integer", "minus a variable"])
def test_cumulative_as_an_arithmetic_term_message(run, constraint):
    # the other arithmetic forms give the same explicit message instead of an internal AttributeError or an assert without message
    r = run(X3 + f"satisfy({constraint})")
    assert_fails(r)
    assert "has no value" in r.stdout, r.report()


def test_cumulative_with_a_condition_is_still_posted(run):
    # a component Cumulative subject to a condition is a valid constraint, posted as a constraint cumulative
    r = run(X3 + f"satisfy({C} <= 2)")
    assert r.ok and r.xml.find("constraints/cumulative") is not None, r.report()
