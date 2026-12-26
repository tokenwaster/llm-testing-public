"""Run the supplied tests without changing them (pytest is unavailable here)."""
import importlib.util
import sys
import types


class Raises:
    def __init__(self, exception):
        self.exception = exception

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        if exc_type is None:
            raise AssertionError(f"{self.exception.__name__} was not raised")
        return issubclass(exc_type, self.exception)


pytest = types.ModuleType("pytest")
pytest.raises = lambda exception: Raises(exception)
sys.modules["pytest"] = pytest

spec = importlib.util.spec_from_file_location("test_collkit", "tests/test_collkit.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

tests = [(name, value) for name, value in vars(module).items()
         if name.startswith("test_") and callable(value)]
for name, test in tests:
    test()
    print(f"PASS {name}")
print(f"{len(tests)} tests passed")

# Boundary checks for the repaired sliding-window calculation.
from collkit import unique, windows
assert windows([1, 2], 2) == [[1, 2]]
assert windows([1, 2], 3) == []
assert windows([], 1) == []
assert unique([]) == []
