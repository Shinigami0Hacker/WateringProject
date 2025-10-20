"""
Migration runner for Smart Farm Control System
"""
import os
import sys
from datetime import datetime
from sqlalchemy import text
from database import engine, SessionLocal, get_migration_status, mark_migration_applied

class MigrationRunner:
    def __init__(self):
        self.migrations_dir = "migrations"
        self.db = SessionLocal()
    
    def run_migrations(self):
        """Run all pending migrations"""
        print("🔄 Running database migrations...")
        
        # Get list of migration files
        migration_files = self.get_migration_files()
        
        if not migration_files:
            print("✅ No migrations found")
            return
        
        applied_count = 0
        for migration_file in migration_files:
            if not self.is_migration_applied(migration_file):
                print(f"📝 Applying migration: {migration_file}")
                self.apply_migration(migration_file)
                applied_count += 1
            else:
                print(f"⏭️  Skipping already applied migration: {migration_file}")
        
        print(f"✅ Applied {applied_count} migrations")
    
    def get_migration_files(self):
        """Get list of migration files in chronological order"""
        if not os.path.exists(self.migrations_dir):
            return []
        
        migration_files = []
        for filename in os.listdir(self.migrations_dir):
            if filename.endswith('.sql'):
                migration_files.append(filename)
        
        # Sort by filename (which should include timestamp)
        migration_files.sort()
        return migration_files
    
    def is_migration_applied(self, migration_file):
        """Check if migration has been applied"""
        migration_name = migration_file.replace('.sql', '')
        return get_migration_status(migration_name, self.db)
    
    def apply_migration(self, migration_file):
        """Apply a single migration"""
        migration_path = os.path.join(self.migrations_dir, migration_file)
        migration_name = migration_file.replace('.sql', '')
        
        try:
            # Read migration SQL
            with open(migration_path, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            # Execute migration
            with engine.connect() as connection:
                # Split SQL by semicolon and execute each statement
                statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
                for statement in statements:
                    if statement:
                        connection.execute(text(statement))
                connection.commit()
            
            # Mark migration as applied
            mark_migration_applied(migration_name, self.db)
            print(f"✅ Successfully applied migration: {migration_name}")
            
        except Exception as e:
            print(f"❌ Failed to apply migration {migration_name}: {str(e)}")
            raise
    
    def create_migration(self, name: str, description: str = ""):
        """Create a new migration file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{name}.sql"
        filepath = os.path.join(self.migrations_dir, filename)
        
        # Create migration template
        template = f"""-- Migration: {name}
-- Description: {description}
-- Created: {datetime.now().isoformat()}

-- Add your SQL statements here
-- Example:
-- CREATE TABLE example_table (
--     id INTEGER PRIMARY KEY,
--     name TEXT NOT NULL,
--     created_at DATETIME DEFAULT CURRENT_TIMESTAMP
-- );

"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(template)
        
        print(f"📝 Created migration file: {filename}")
        return filename
    
    def rollback_migration(self, migration_name: str):
        """Rollback a specific migration (manual process)"""
        print(f"⚠️  Rollback for {migration_name} must be done manually")
        print("Please create a rollback migration with the reverse SQL statements")

def main():
    """Main function for command line usage"""
    runner = MigrationRunner()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "migrate":
            runner.run_migrations()
        elif command == "create":
            if len(sys.argv) < 3:
                print("Usage: python migration_runner.py create <migration_name> [description]")
                return
            name = sys.argv[2]
            description = sys.argv[3] if len(sys.argv) > 3 else ""
            runner.create_migration(name, description)
        else:
            print("Available commands: migrate, create")
    else:
        runner.run_migrations()

if __name__ == "__main__":
    main()

