#!/usr/bin/env python3
"""
Markdown File PK/DK Classifier and Renamer

This script analyzes markdown files and classifies them as:
- PK (手続的知識 - Procedural Knowledge): HOW-TO, step-by-step, workflows
- DK (宣言的知識 - Declarative Knowledge): Concepts, facts, reference docs

Then renames files to include PK or DK suffix before .md extension.
"""

import os
import re
from pathlib import Path
from typing import Tuple, List
import shutil

# Keywords for classification
PK_KEYWORDS = [
    'guide', 'workflow', 'setup', 'installation', 'how to', 'tutorial',
    'step', 'process', 'procedure', 'instruction', 'quick start',
    'automated', 'execution', 'implementation', 'deployment',
    'quickstart', 'quick_start', 'import_guide', 'setup_guide',
    'execution_plan', 'master_execution', 'completion_summary',
    '手順', 'やり方', '方法', '実装', 'セットアップ'
]

DK_KEYWORDS = [
    'overview', 'reference', 'summary', 'analysis', 'report',
    'research', 'context', 'policy', 'structure', 'architecture',
    'definition', 'concept', 'theory', 'explanation', 'description',
    'readme', 'documentation', 'specification', 'schema',
    '概要', '説明', '定義', '解説', '仕様', 'レポート', '分析'
]

def analyze_file_content(file_path: Path) -> str:
    """
    Analyze file content to determine if it's PK or DK.

    Returns:
        'PK' for procedural knowledge
        'DK' for declarative knowledge
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read().lower()
            filename = file_path.name.lower()

            # Check filename first
            pk_count = sum(1 for kw in PK_KEYWORDS if kw.lower() in filename)
            dk_count = sum(1 for kw in DK_KEYWORDS if kw.lower() in filename)

            # Check content (first 500 chars for efficiency)
            content_sample = content[:1000]
            pk_content_count = sum(1 for kw in PK_KEYWORDS if kw.lower() in content_sample)
            dk_content_count = sum(1 for kw in DK_KEYWORDS if kw.lower() in content_sample)

            # Look for procedural indicators
            has_numbered_steps = bool(re.search(r'\n\s*\d+[\.\)]\s+', content_sample))
            has_commands = bool(re.search(r'```(bash|python|sh|cmd)', content_sample))
            has_checklist = bool(re.search(r'\n\s*[-*]\s+\[[ x]\]', content_sample))

            # Calculate scores
            pk_score = pk_count * 2 + pk_content_count
            dk_score = dk_count * 2 + dk_content_count

            if has_numbered_steps:
                pk_score += 3
            if has_commands:
                pk_score += 2
            if has_checklist:
                pk_score += 2

            # Default to DK if unclear
            return 'PK' if pk_score > dk_score else 'DK'

    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return 'DK'  # Default to DK on error

def rename_file_with_classification(file_path: Path, dry_run: bool = True) -> Tuple[bool, str, str]:
    """
    Rename a file to include PK or DK classification.

    Returns:
        (success, old_name, new_name)
    """
    # Skip if already has PK or DK
    stem = file_path.stem
    if stem.endswith('_PK') or stem.endswith('_DK'):
        return (False, str(file_path), str(file_path))

    # Determine classification
    classification = analyze_file_content(file_path)

    # Build new filename
    new_stem = f"{stem}_{classification}"
    new_name = file_path.parent / f"{new_stem}.md"

    # Perform rename
    if not dry_run:
        try:
            file_path.rename(new_name)
            return (True, str(file_path), str(new_name))
        except Exception as e:
            print(f"Error renaming {file_path}: {e}")
            return (False, str(file_path), str(file_path))
    else:
        return (True, str(file_path), str(new_name))

def process_directory(root_dir: str, dry_run: bool = True, exclude_dirs: List[str] = None) -> dict:
    """
    Process all markdown files in a directory.

    Returns:
        Dictionary with statistics
    """
    if exclude_dirs is None:
        exclude_dirs = ['venv', '.git', 'node_modules', '__pycache__']

    root_path = Path(root_dir)
    stats = {
        'total': 0,
        'renamed': 0,
        'skipped': 0,
        'pk_count': 0,
        'dk_count': 0,
        'changes': []
    }

    # Find all markdown files
    for md_file in root_path.rglob('*.md'):
        # Skip excluded directories
        if any(excluded in md_file.parts for excluded in exclude_dirs):
            continue

        # Skip LICENSE files
        if 'LICENSE' in md_file.name:
            continue

        stats['total'] += 1

        success, old_name, new_name = rename_file_with_classification(md_file, dry_run)

        if success and old_name != new_name:
            stats['renamed'] += 1
            if '_PK.md' in new_name:
                stats['pk_count'] += 1
            else:
                stats['dk_count'] += 1
            stats['changes'].append((old_name, new_name))
        else:
            stats['skipped'] += 1

    return stats

def main():
    """Main execution function."""
    import argparse

    parser = argparse.ArgumentParser(description='Classify and rename markdown files with PK/DK suffixes')
    parser.add_argument('directory', help='Root directory to process')
    parser.add_argument('--execute', action='store_true', help='Actually rename files (default is dry-run)')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of files to show in output')

    args = parser.parse_args()

    print(f"{'='*80}")
    print(f"Markdown PK/DK Classifier")
    print(f"{'='*80}")
    print(f"Directory: {args.directory}")
    print(f"Mode: {'EXECUTE' if args.execute else 'DRY-RUN'}")
    print(f"{'='*80}\n")

    stats = process_directory(args.directory, dry_run=not args.execute)

    print(f"\n{'='*80}")
    print(f"STATISTICS")
    print(f"{'='*80}")
    print(f"Total files found: {stats['total']}")
    print(f"Files renamed: {stats['renamed']}")
    print(f"Files skipped (already classified): {stats['skipped']}")
    print(f"PK (Procedural): {stats['pk_count']}")
    print(f"DK (Declarative): {stats['dk_count']}")
    print(f"{'='*80}\n")

    if stats['changes']:
        print(f"CHANGES {'(DRY-RUN)' if not args.execute else ''}:")
        print(f"{'='*80}")

        limit = args.limit if args.limit else len(stats['changes'])
        for old, new in stats['changes'][:limit]:
            old_name = Path(old).name
            new_name = Path(new).name
            classification = 'PK' if '_PK.md' in new else 'DK'
            print(f"[{classification}] {old_name}")
            print(f"  -> {new_name}\n")

        if limit < len(stats['changes']):
            print(f"... and {len(stats['changes']) - limit} more files\n")

    if not args.execute:
        print(f"\n{'='*80}")
        print(f"DRY-RUN MODE - No files were actually renamed")
        print(f"Run with --execute to apply changes")
        print(f"{'='*80}")

if __name__ == '__main__':
    main()
