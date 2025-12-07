"""
Quick Version History Query Script
Run this to check version history immediately
"""

import duckdb
import sys

def show_version_history(limit=10):
    """Display recent version history"""
    conn = duckdb.connect('data/version_history.duckdb', read_only=True)
    
    print("\n" + "="*80)
    print("📚 GCC9BOX VERSION HISTORY")
    print("="*80 + "\n")
    
    df = conn.execute(f"""
        SELECT 
            version_id as ID,
            version_tag as Tag,
            SUBSTR(commit_hash, 1, 8) as Commit,
            commit_timestamp as Timestamp,
            files_changed as Files,
            insertions as '+',
            deletions as '-',
            SUBSTR(commit_message, 1, 60) || '...' as Message
        FROM version_history
        ORDER BY commit_timestamp DESC
        LIMIT {limit}
    """).df()
    
    print(df.to_string(index=False))
    print("\n" + "="*80 + "\n")
    
    conn.close()

def show_version_details(version_id):
    """Display detailed information about a specific version"""
    conn = duckdb.connect('data/version_history.duckdb', read_only=True)
    
    # Get version info
    version = conn.execute("""
        SELECT * FROM version_history WHERE version_id = ?
    """, [version_id]).df()
    
    if len(version) == 0:
        print(f"❌ Version {version_id} not found")
        conn.close()
        return
    
    print("\n" + "="*80)
    print(f"📦 VERSION {version_id} DETAILS")
    print("="*80 + "\n")
    
    print(f"Tag:       {version['version_tag'].iloc[0]}")
    print(f"Commit:    {version['commit_hash'].iloc[0]}")
    print(f"Timestamp: {version['commit_timestamp'].iloc[0]}")
    print(f"Changes:   {version['files_changed'].iloc[0]} files, +{version['insertions'].iloc[0]} -{version['deletions'].iloc[0]}")
    print(f"\nMessage:\n{version['commit_message'].iloc[0]}")
    
    # Get file changes
    files = conn.execute("""
        SELECT 
            file_path as File,
            change_type as Type,
            lines_added as '+',
            lines_removed as '-'
        FROM file_changes 
        WHERE version_id = ?
        ORDER BY file_path
    """, [version_id]).df()
    
    print("\n" + "-"*80)
    print("FILE CHANGES:")
    print("-"*80 + "\n")
    print(files.to_string(index=False))
    print("\n" + "="*80 + "\n")
    
    conn.close()

def restore_instructions(version_id):
    """Show instructions to restore to a specific version"""
    conn = duckdb.connect('data/version_history.duckdb', read_only=True)
    
    version = conn.execute("""
        SELECT commit_hash FROM version_history WHERE version_id = ?
    """, [version_id]).df()
    
    if len(version) == 0:
        print(f"❌ Version {version_id} not found")
        conn.close()
        return
    
    commit_hash = version['commit_hash'].iloc[0]
    
    print("\n" + "="*80)
    print(f"🔄 RESTORE TO VERSION {version_id}")
    print("="*80 + "\n")
    print("To restore to this version, run:")
    print(f"\n  git checkout {commit_hash}\n")
    print("To create a new branch from this version:")
    print(f"\n  git checkout -b restore-v{version_id} {commit_hash}\n")
    print("To reset current branch to this version (⚠️ DESTRUCTIVE):")
    print(f"\n  git reset --hard {commit_hash}\n")
    print("="*80 + "\n")
    
    conn.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "list":
            limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
            show_version_history(limit)
        
        elif command == "show":
            if len(sys.argv) < 3:
                print("Usage: python check_version.py show <version_id>")
            else:
                version_id = int(sys.argv[2])
                show_version_details(version_id)
        
        elif command == "restore":
            if len(sys.argv) < 3:
                print("Usage: python check_version.py restore <version_id>")
            else:
                version_id = int(sys.argv[2])
                restore_instructions(version_id)
        
        else:
            print("Unknown command. Use: list, show, or restore")
    
    else:
        # Default: show recent history
        show_version_history()
