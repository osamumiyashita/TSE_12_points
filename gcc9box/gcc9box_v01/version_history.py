"""
GCC9BOX Version History Database Setup
Creates and manages version history in DuckDB
"""

import duckdb
from datetime import datetime
import subprocess
import json

class VersionHistoryDB:
    def __init__(self, db_path='data/version_history.duckdb'):
        self.db_path = db_path
        self.conn = duckdb.connect(db_path)
        self._create_tables()
    
    def _create_tables(self):
        """Create version history tables"""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS version_history (
                version_id INTEGER PRIMARY KEY,
                version_tag VARCHAR,
                commit_hash VARCHAR,
                commit_timestamp TIMESTAMP,
                commit_message TEXT,
                files_changed INTEGER,
                insertions INTEGER,
                deletions INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS file_changes (
                change_id INTEGER PRIMARY KEY,
                version_id INTEGER,
                file_path VARCHAR,
                change_type VARCHAR,  -- 'modified', 'created', 'deleted'
                lines_added INTEGER,
                lines_removed INTEGER,
                FOREIGN KEY (version_id) REFERENCES version_history(version_id)
            )
        """)
    
    def add_version_from_git(self, version_tag=None):
        """Add current git commit to version history"""
        try:
            # Get latest commit info
            commit_hash = subprocess.check_output(
                ['git', 'rev-parse', 'HEAD'],
                text=True
            ).strip()
            
            commit_message = subprocess.check_output(
                ['git', 'log', '-1', '--pretty=%B'],
                text=True
            ).strip()
            
            commit_timestamp = subprocess.check_output(
                ['git', 'log', '-1', '--pretty=%cI'],
                text=True
            ).strip()
            
            # Get stats
            stats = subprocess.check_output(
                ['git', 'show', '--stat', '--format='],
                text=True
            )
            
            # Parse stats
            lines = stats.strip().split('\n')
            files_changed = 0
            insertions = 0
            deletions = 0
            
            for line in lines:
                if 'files changed' in line or 'file changed' in line:
                    parts = line.split(',')
                    for part in parts:
                        if 'file' in part:
                            files_changed = int(part.split()[0])
                        elif 'insertion' in part:
                            insertions = int(part.split()[0])
                        elif 'deletion' in part:
                            deletions = int(part.split()[0])
            
            # Get next version_id
            result = self.conn.execute(
                "SELECT COALESCE(MAX(version_id), 0) + 1 FROM version_history"
            ).fetchone()
            version_id = result[0]
            
            # Insert version record
            self.conn.execute("""
                INSERT INTO version_history (
                    version_id, version_tag, commit_hash, commit_timestamp,
                    commit_message, files_changed, insertions, deletions
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                version_id, version_tag, commit_hash, commit_timestamp,
                commit_message, files_changed, insertions, deletions
            ])
            
            # Get file changes
            file_stats = subprocess.check_output(
                ['git', 'show', '--numstat', '--format='],
                text=True
            ).strip().split('\n')
            
            for line in file_stats:
                if line.strip():
                    parts = line.split('\t')
                    if len(parts) >= 3:
                        added = parts[0] if parts[0] != '-' else '0'
                        removed = parts[1] if parts[1] != '-' else '0'
                        file_path = parts[2]
                        
                        # Determine change type
                        if added == '0' and removed != '0':
                            change_type = 'deleted'
                        elif added != '0' and removed == '0':
                            change_type = 'created'
                        else:
                            change_type = 'modified'
                        
                        # Get next change_id
                        result = self.conn.execute(
                            "SELECT COALESCE(MAX(change_id), 0) + 1 FROM file_changes"
                        ).fetchone()
                        change_id = result[0]
                        
                        self.conn.execute("""
                            INSERT INTO file_changes (
                                change_id, version_id, file_path, change_type,
                                lines_added, lines_removed
                            ) VALUES (?, ?, ?, ?, ?, ?)
                        """, [
                            change_id, version_id, file_path, change_type,
                            int(added), int(removed)
                        ])
            
            print(f"✅ Version {version_tag or version_id} added to history")
            print(f"   Commit: {commit_hash[:8]}")
            print(f"   Timestamp: {commit_timestamp}")
            print(f"   Files changed: {files_changed}")
            print(f"   +{insertions} -{deletions}")
            
            return version_id
            
        except Exception as e:
            print(f"❌ Error adding version: {e}")
            return None
    
    def get_version_history(self, limit=10):
        """Get recent version history"""
        return self.conn.execute(f"""
            SELECT 
                version_id,
                version_tag,
                commit_hash,
                commit_timestamp,
                files_changed,
                insertions,
                deletions,
                SUBSTR(commit_message, 1, 100) as message_preview
            FROM version_history
            ORDER BY commit_timestamp DESC
            LIMIT {limit}
        """).df()
    
    def get_version_details(self, version_id):
        """Get detailed information about a specific version"""
        version_info = self.conn.execute("""
            SELECT * FROM version_history WHERE version_id = ?
        """, [version_id]).df()
        
        file_changes = self.conn.execute("""
            SELECT * FROM file_changes WHERE version_id = ?
            ORDER BY file_path
        """, [version_id]).df()
        
        return version_info, file_changes
    
    def close(self):
        """Close database connection"""
        self.conn.close()


if __name__ == "__main__":
    # Initialize database
    db = VersionHistoryDB()
    
    # Add current version
    version_id = db.add_version_from_git(version_tag='v1.4.0')
    
    # Show recent history
    print("\n📊 Recent Version History:")
    print(db.get_version_history())
    
    # Close connection
    db.close()
