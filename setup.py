import sys
from pathlib import Path

def setup_dashboard():
    """Initialize database and load sample data"""
    print("=" * 60)
    print("Sports Analytics Dashboard Setup")
    print("=" * 60)
    print()
    
    try:
        from db import init_db
        from ingest import ingest_sample_season_stats
        
        print("Step 1: Creating database schema")
        init_db()
        print("Database schema created successfully")
        print()
        
        print("Step 2: Loading sample data")
        ingest_sample_season_stats()
        print("Sample data loaded successfully")
        print()
        
        print("=" * 60)
        print("Setup complete")
        print("=" * 60)
        
    except ImportError as e:
        print(f"Missing dependencies: {e}")
        print()
        print("Please install required packages:")
        print("  pip install -r requirements.txt")
        sys.exit(1)
        
    except Exception as e:
        print(f"Setup failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    setup_dashboard()
