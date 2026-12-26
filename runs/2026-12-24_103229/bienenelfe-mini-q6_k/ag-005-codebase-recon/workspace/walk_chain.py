import importlib

START = "mod_27"

def main():
    current = START
    tokens = []
    for i in range(7):
        module = importlib.import_module("pipeline." + current)
        token = module.SECRET_TOKEN
        tokens.append(token)
        print(f"step {i+1}: {module.__name__} token={token} next={getattr(module, 'NEXT', None)}")
        current = getattr(module, "NEXT", None)
        if current is None:
            break
    print("ANSWER:", tokens[-1])
    with open("answer.txt", "w") as f:
        f.write(tokens[-1] + "\n")

if __name__ == "__main__":
    main()
