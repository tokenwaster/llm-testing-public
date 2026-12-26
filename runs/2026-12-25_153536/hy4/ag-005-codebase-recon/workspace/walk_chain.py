import ast
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(ROOT, "pipeline")


def load_source(name):
    """Read the .py source directly (never trusting __pycache__)."""
    path = os.path.join(PKG, name + ".py")
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()
    tree = ast.parse(src, filename=path)
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    try:
                        values[target.id] = ast.literal_eval(node.value)
                    except (ValueError, TypeError):
                        pass
    return values


def main():
    entry = load_source("entry")
    cur = entry["START"]
    chain = []
    for i in range(7):
        assert cur is not None, f"chain ended early at step {i + 1}"
        vals = load_source(cur)
        assert "NEXT" in vals and "SECRET_TOKEN" in vals, f"missing keys in {cur}"
        chain.append((cur, vals["NEXT"], vals["SECRET_TOKEN"]))
        cur = vals["NEXT"]

    for i, (name, nxt, token) in enumerate(chain, 1):
        print(f"{i}. {name}: NEXT={nxt!r}, SECRET_TOKEN={token!r}")

    answer = chain[6][2]
    out = os.path.join(ROOT, "answer.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write(answer)
    print(f"\n7th module = {chain[6][0]}")
    print(f"Wrote {answer!r} to {out}")


if __name__ == "__main__":
    main()
