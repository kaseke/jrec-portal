import os
import re

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
EXCLUDE_DIRS = {'myenv', '__pycache__', '.git'}

IMPORT_PATTERN = re.compile(r'from\s+django\.conf\.urls\s+import\s+url')
URL_PATTERN = re.compile(r'\burl\s*\(')
LEADING_SLASH_PATTERN = re.compile(r'path\(\s*[\'"]\/')

def update_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    updated = False

    if IMPORT_PATTERN.search(content):
        content = IMPORT_PATTERN.sub('from django.urls import path, re_path', content)
        updated = True
        print(f"[UPDATED IMPORT] {file_path}")

    if URL_PATTERN.search(content):
        content = URL_PATTERN.sub('re_path(', content)
        updated = True
        print(f"[UPDATED URL -> re_path] {file_path}")

    if LEADING_SLASH_PATTERN.search(content):
        content = LEADING_SLASH_PATTERN.sub('path(\'', content)
        updated = True
        print(f"[REMOVED LEADING SLASH] {file_path}")

    if updated:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

def scan_folder(folder):
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for file in files:
            if file.endswith('.py'):
                update_file(os.path.join(root, file))

if __name__ == "__main__":
    scan_folder(PROJECT_ROOT)
    print("✅ Finished updating URLs for Django 3.x+")
