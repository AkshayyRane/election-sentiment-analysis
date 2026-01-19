import glob
import os
import json

# Check where we are
print(f"Current Working Directory: {os.getcwd()}")

# Check if data folder exists
if os.path.exists('data'):
    print("✅ 'data' folder found.")
else:
    print("❌ 'data' folder NOT found. Check folder name.")

# Check for JSON files
files = glob.glob('data/*.json')
print(f"Found {len(files)} JSON files in 'data/'.")

if len(files) == 0:
    print("⚠️  No .json files found! Do they have a different extension? (e.g. .txt, .jsonl)")
else:
    # Check the content of the first file
    first_file = files[0]
    print(f"\nChecking first file: {first_file}")
    try:
        with open(first_file, 'r', encoding='utf-8') as f:
            first_line = f.readline()
            print(f"First line content: {first_line[:100]}...") # Print first 100 chars
            
            # Test parsing
            json.loads(first_line)
            print("✅ First line valid JSON.")
    except Exception as e:
        print(f"❌ Error reading/parsing file: {e}")
