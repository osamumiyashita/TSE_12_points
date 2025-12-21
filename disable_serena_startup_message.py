"""
Script to disable Serena startup instructions in all project directories.
This script finds all .serena/project.yml files and adds 'initial_instructions' to excluded_tools.
"""

import os
import sys
import yaml
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def find_serena_projects(root_dir):
    """Find all .serena/project.yml files recursively."""
    serena_projects = []
    for root, dirs, files in os.walk(root_dir):
        if '.serena' in dirs:
            project_yml = os.path.join(root, '.serena', 'project.yml')
            if os.path.exists(project_yml):
                serena_projects.append(project_yml)
    return serena_projects

def update_project_yml(file_path):
    """Update project.yml to exclude initial_instructions."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if already excluded
        if 'initial_instructions' in content:
            print(f"✓ Already configured: {file_path}")
            return False

        # Simple string replacement approach (preserves comments and formatting)
        if 'excluded_tools: []' in content:
            updated_content = content.replace(
                'excluded_tools: []',
                'excluded_tools: [initial_instructions]'
            )
        elif 'excluded_tools:' in content:
            # Already has some excluded tools, need to parse YAML
            with open(file_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)

            if 'excluded_tools' in config:
                if 'initial_instructions' not in config['excluded_tools']:
                    config['excluded_tools'].append('initial_instructions')
                    with open(file_path, 'w', encoding='utf-8') as f:
                        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
                    print(f"✓ Updated: {file_path}")
                    return True
            return False
        else:
            print(f"⚠ Warning: No excluded_tools field found in {file_path}")
            return False

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(updated_content)

        print(f"✓ Updated: {file_path}")
        return True

    except Exception as e:
        print(f"✗ Error updating {file_path}: {e}")
        return False

def main():
    # Start from OneDrive root to find all projects
    onedrive_root = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント"

    print(f"Searching for Serena projects in: {onedrive_root}")
    print("=" * 80)

    projects = find_serena_projects(onedrive_root)

    if not projects:
        print("No Serena projects found.")
        return

    print(f"Found {len(projects)} Serena project(s):\n")

    updated_count = 0
    for project in projects:
        if update_project_yml(project):
            updated_count += 1

    print("=" * 80)
    print(f"\nSummary: Updated {updated_count} out of {len(projects)} project(s)")
    print("\n✓ Serena startup messages are now disabled in all projects!")

if __name__ == "__main__":
    main()
