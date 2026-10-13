import importlib
from pipeline import entry

current = entry.START
chain = []
for i in range(7):
    mod = importlib.import_module(f"pipeline.{current}")
    chain.append((current, mod.SECRET_TOKEN, mod.NEXT))
    print(f"{i+1}: {current} token={mod.SECRET_TOKEN} next={mod.NEXT}")
    if i < 6:
        if mod.NEXT is None:
            print("Chain ended early!")
            break
        current = mod.NEXT

# write 7th token
seventh_token = chain[6][1]
print(f"7th: {chain[6]}")
with open("answer.txt", "w") as f:
    f.write(seventh_token)
