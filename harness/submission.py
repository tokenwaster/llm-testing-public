"""Unprivileged function runner inside the restricted workspace."""
import ast
import importlib
import os
import sys


def main():
    channel = os.fdopen(os.dup(1), "w")
    os.dup2(2, 1)
    sys.path.insert(0, os.getcwd())
    cache = {}
    for line in sys.stdin:
        try:
            module, name, args, kwargs, callbacks = ast.literal_eval(line)
            for pos, pairs in callbacks:
                args[pos] = dict(pairs).__getitem__
            if module not in cache:
                cache[module] = importlib.import_module(module)
            value = getattr(cache[module], name)(*args, **kwargs)
            reply = ("ok", value, args[0] if module == "inventory" else None)
        except Exception as exc:
            reply = ("error", type(exc).__name__, str(exc)[:512])
        print(ascii(reply), file=channel, flush=True)


if __name__ == "__main__":
    main()
