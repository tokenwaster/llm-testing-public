import sys
import os

# Add pipeline to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'pipeline'))

import entry

# Dynamically import modules and trace the chain
current_name = entry.START
visited = []

for i in range(7):  # visit 7 modules
    mod = __import__(f"pipeline.{current_name}")
    token = mod.SECRET_TOKEN
    nxt = mod.NEXT
    visited.append((current_name, token, nxt))
    if i < 6:  # move to next if not last
        current_name = nxt

# Print the chain
for i, (name, token, nxt) in enumerate(visited):
    print(f"{i+1}: {name} -> token={token}, NEXT={nxt}")

# The 7th module's token
seventh_name, seventh_token, seventh_nxt = visited[6]
print(f"\n7th module: {seventh_name}")
print(f"SECRET_TOKEN: {seventh_token}")

# Write to answer.txt
with open("answer.txt", "w") as f:
    f.write(seventh_token)
print(f"\nWritten to answer.txt: {seventh_token}")