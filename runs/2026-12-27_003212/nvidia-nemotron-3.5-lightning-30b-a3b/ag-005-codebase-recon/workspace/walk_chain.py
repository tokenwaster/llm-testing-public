import sys
import os
import importlib

pipeline_dir = "pipeline"
sys.path.insert(0, pipeline_dir)

# Read START from entry.py
import entry
start = entry.START

# Walk the chain
current_module_name = start
tokens_visited = []

for step in range(7):  # visit 7 modules total
    # Import the module
    mod = importlib.import_module(current_module_name)
    secret_token = mod.SECRET_TOKEN
    next_name = mod.NEXT
    
    tokens_visited.append((current_module_name, secret_token, next_name))
    
    if step < 6:  # not the last step
        current_module_name = next_name

# The 7th module's token
seventh_module_name, seventh_token, seventh_next = tokens_visited[6]
print(f"7th module: {seventh_module_name}")
print(f"SECRET_TOKEN: {seventh_token}")
print(f"NEXT: {seventh_next}")

# Write to answer.txt
with open("answer.txt", "w") as f:
    f.write(seventh_token)

print(f"Written to answer.txt: {seventh_token}")