"""Synthetic test-order workload; each invocation starts with fresh state."""
import sys
import unittest


def run(order, polluter, victim, cleaner):
    state = {}

    def execute(name):
        if name == polluter:
            state["shared"] = "poisoned"
        elif name == cleaner:
            state.pop("shared", None)
        elif name == victim:
            if state.get("shared") is not None:
                raise AssertionError(f"{victim}: leaked shared state")
        else:
            state[name] = True

    suite = unittest.TestSuite(
        unittest.FunctionTestCase(lambda name=name: execute(name), description=name)
        for name in order
    )
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    from json import loads

    sys.exit(0 if run(**loads(sys.argv[1])) else 1)
