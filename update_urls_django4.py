#!/usr/bin/env python3
import os
import re

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

def fix_urls_file(file_path):
    with open(file_path, 'r') as f:
        content = f.read()

    modified = False

    # Ensure import line exists
    if 'from django.urls import' in content:
        if 're_path' not in content:
            # Add re_path to existing import line
            content = re.sub(r'from django.urls import (.*)',
                             r'from django.urls import \1, re_path',
                             content)
            modified = True
    else:
        # Add full import line at the top
        content = 'from django.urls import path, re_path\n' + content
        modified = True

    # Replace url(...) with re_path(...)
    if 'url(' in content:
        content = re.sub(r'\burl\(', 're_path(', content)
        modified = True

    # Optional: convert regex strings to raw strings (r"") if missing
    pattern_regex = re.compile(r're_path\((["\'])([^r].*?)\1')
    content, count = pattern_regex.subn(r're_path(r"\2"', content)
    if count > 0:
        modified = True

    if modified:
        with open(file_path, 'w') as f:
            f.write(content)
        print(f"[FIXED] {file_path}")

def scan_and_fix(root_dir):
    for subdir, _, files in os.walk(root_dir):
        for file in files:
            if file == 'urls.py':
                full_path = os.path.join(subdir, file)
                fix_urls_file(full_path)

if __name__ == "__main__":
    scan_and_fix(PROJECT_ROOT)
    print("✅ All urls.py files have been processed.")
