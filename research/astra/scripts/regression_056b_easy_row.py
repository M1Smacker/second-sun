"""Regression for the duplicate host key that stopped the 056 bench."""
import ast
from pathlib import Path
import unittest


class EasyRowRegression(unittest.TestCase):
    def test_old_expression_reproduces_duplicate_keyword_crash(self):
        credit = {'host': 'credit-host'}
        with self.assertRaisesRegex(TypeError, 'multiple values.*host'):
            dict(host='expected-host', **credit)

    def test_credit_host_is_overridden_without_duplicate_keyword_error(self):
        source = Path(__file__).with_name('056_bench.py').read_text(encoding='utf-8')
        tree = ast.parse(source)
        call = next(node for node in ast.walk(tree)
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == 'append' and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == 'easy'
                    and any(isinstance(arg, ast.Dict) and any(
                        isinstance(key, ast.Constant) and key.value == 'matching_score'
                        for key in arg.keys) for arg in node.args))
        expression = ast.Expression(call.args[0])
        ast.fix_missing_locations(expression)
        row = eval(compile(expression, '<056 easy row>', 'eval'), {}, {
            'credit': {'host': 'credit-host', 'events': 1}, 't': 'expected-host',
            's': 'native', 'actual': 12.5,
        })
        self.assertEqual(row, {
            'host': 'expected-host', 'events': 1, 'sign': 'native', 'matching_score': 12.5,
        })


if __name__ == '__main__':
    unittest.main(verbosity=2)
