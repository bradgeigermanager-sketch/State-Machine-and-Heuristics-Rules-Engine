import unittest

from validation import (
    LENGTH, TIME, Dimension, ValidationError, check_contract,
    evaluate_expression, require_same_dimension, truth_table_equivalent,
)


class ExpressionTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(evaluate_expression("2*x + 3", {"x": 4}), 11)

    def test_allowed_math_function(self):
        self.assertEqual(evaluate_expression("sqrt(x)", {"x": 9}), 3)

    def test_comparison(self):
        self.assertTrue(evaluate_expression("x >= 2", {"x": 2}))

    def test_unknown_symbol_rejected(self):
        with self.assertRaises(ValidationError):
            evaluate_expression("x + y", {"x": 1})

    def test_attribute_access_rejected(self):
        with self.assertRaises(ValidationError):
            evaluate_expression("x.real", {"x": 1})

    def test_arbitrary_function_rejected(self):
        with self.assertRaises(ValidationError):
            evaluate_expression("__import__('os')", {})

    def test_boolean_expression_rejected(self):
        with self.assertRaises(ValidationError):
            evaluate_expression("x and y", {"x": 1, "y": 2})

    def test_non_finite_result_rejected(self):
        with self.assertRaises(ValidationError):
            evaluate_expression("1e309", {})

    def test_domain_error_propagates(self):
        with self.assertRaises(ValueError):
            evaluate_expression("sqrt(x)", {"x": -1})


class DimensionTests(unittest.TestCase):
    def test_matching_dimensions_can_be_added(self):
        self.assertEqual(require_same_dimension(LENGTH, LENGTH), LENGTH)

    def test_incompatible_dimensions_rejected(self):
        with self.assertRaises(ValidationError):
            require_same_dimension(LENGTH, TIME)

    def test_multiplication_adds_exponents(self):
        self.assertEqual(LENGTH.multiply(TIME), Dimension((1, 0, 1)))

    def test_division_subtracts_exponents(self):
        self.assertEqual(LENGTH.divide(TIME), Dimension((1, 0, -1)))

    def test_power_scales_exponents(self):
        self.assertEqual(LENGTH.scale(2), Dimension((2, 0, 0)))

    def test_basis_mismatch_rejected(self):
        with self.assertRaises(ValidationError):
            require_same_dimension(LENGTH, Dimension((1, 0)))


class LogicTests(unittest.TestCase):
    def test_contract_passes(self):
        result = check_contract({"x": 3}, 9,
            (lambda v: v["x"] >= 0,),
            (lambda v, y: y == v["x"] ** 2,))
        self.assertTrue(result.passed)

    def test_precondition_failure_blocks_postcondition(self):
        result = check_contract({"x": -1}, 1,
            (lambda v: v["x"] >= 0,),
            (lambda v, y: y == v["x"] ** 2,))
        self.assertFalse(result.preconditions_passed)
        self.assertFalse(result.postconditions_passed)

    def test_postcondition_failure_detected(self):
        result = check_contract({"x": 3}, 8,
            (lambda v: v["x"] >= 0,),
            (lambda v, y: y == v["x"] ** 2,))
        self.assertFalse(result.passed)

    def test_implication_not_automatically_equivalence(self):
        equivalent, counterexamples = truth_table_equivalent(
            lambda v: (not v["p"]) or v["q"],
            lambda v: (not v["q"]) or v["p"], ("p", "q"))
        self.assertFalse(equivalent)
        self.assertTrue(counterexamples)

    def test_commutativity_equivalence_truth_table(self):
        equivalent, counterexamples = truth_table_equivalent(
            lambda v: v["p"] and v["q"],
            lambda v: v["q"] and v["p"], ("p", "q"))
        self.assertTrue(equivalent)
        self.assertEqual(counterexamples, ())

    def test_truth_table_variable_limit(self):
        with self.assertRaises(ValidationError):
            truth_table_equivalent(bool, bool, tuple(f"x{i}" for i in range(17)))


if __name__ == "__main__":
    unittest.main()
