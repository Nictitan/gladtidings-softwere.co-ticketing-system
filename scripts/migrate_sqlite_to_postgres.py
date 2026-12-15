#!/usr/bin/env python3
"""
SQLite to PostgreSQL Migration Script
Migrates data from local SQLite database to PostgreSQL.
Run this after provisioning PostgreSQL on Railway.
"""
import asyncio
import os
import sys
from datetime import datetime
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import get_settings
from app.core.database import Base
from app.models.user import User, UserRole, UserStatus
from app.models.ticket import Ticket, TicketComment, Attachment, AuditLog, PriorityEnum, StatusEnum, SourceEnum, ProductEnum
from app.models.intake_form import IntakeForm, IntakeFormQuestion, IntakeResponse, IntakeFormStatus, QuestionType
from app.core.security import get_password_hash

settings = get_settings()

# Source: SQLite (current local)
SQLITE_URL = "sqlite:///./data/tickets.db"
SQLITE_ASYNC_URL = "sqlite+aiosqlite:///./data/tickets.db"

# Target: PostgreSQL (from settings)
PG_URL = settings.DATABASE_URL
if PG_URL.startswith("postgresql://"):
    PG_ASYNC_URL = PG_URL.replace("postgresql://", "postgresql+asyncpg://")
else:
    PG_ASYNC_URL = PG_URL


async def migrate():
    """Run the migration from SQLite to PostgreSQL."""
    print("=" * 60)
    print("SQLite → PostgreSQL Migration")
    print("=" * 60)
    
    # Check if source exists
    if not os.path.exists("./data/tickets.db"):
        print("❌ Source SQLite database not found at ./data/tickets.db")
        print("   Run the app once to create demo data, or check path.")
        return False
    
    if "sqlite" in PG_ASYNC_URL:
        print("❌ Target DATABASE_URL is still SQLite. Set PostgreSQL URL in .env")
        return False
    
    print(f"📥 Source: {SQLITE_URL}")
    print(f"📤 Target: {PG_URL}")
    print()
    
    # Create engines
    sqlite_engine = create_engine(SQLITE_URL)
    pg_async_engine = create_async_engine(PG_ASYNC_URL, echo=False)
    
    # Create all tables in PostgreSQL
    print("🔧 Creating tables in PostgreSQL...")
    async with pg_async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Tables created")
    
    # Reflect SQLite tables
    inspector = inspect(sqlite_engine)
    tables = inspector.get_table_names()
    print(f"📋 Found {len(tables)} tables in SQLite: {tables}")
    
    # Session factories
    SQLiteSession = sessionmaker(bind=sqlite_engine)
    PgAsyncSession = async_sessionmaker(pg_async_engine, class_=AsyncSession, expire_on_commit=False)
    
    sqlite_session = SQLiteSession()
    
    try:
        # Migration order matters due to foreign keys
        migration_order = [
            "users",
            "settings", 
            "team_members",
            "intake_forms",
            "intake_form_questions",
            "tickets",
            "ticket_comments",
            "attachments",
            "audit_logs",
            "intake_responses",
        ]
        
        for table_name in migration_order:
            if table_name not in tables:
                print(f"⏭️  Skipping {table_name} (not in source)")
                continue
            
            print(f"\n📦 Migrating {table_name}...")
            
            # Get column info
            columns = [c['name'] for c in inspector.get_columns(table_name)]
            pk_columns = inspector.get_pk_constraint(table_name)['constrained_columns']
            
            # Read all rows from SQLite
            rows = sqlite_session.execute(text(f"SELECT * FROM {table_name}")).fetchall()
            print(f"   Found {len(rows)} rows")
            
            if not rows:
                continue
            
            # Insert into PostgreSQL
            async with PgAsyncSession() as pg_session:
                for row in rows:
                    # Build insert statement
                    placeholders = ", ".join([f":{col}" for col in columns])
                    cols_str = ", ".join(columns)
                    
                    # Handle primary key conflicts (use ON CONFLICT DO NOTHING for id columns)
                    if pk_columns:
                        pk = pk_columns[0]
                        stmt = text(f"""
                            INSERT INTO {table_name} ({cols_str}) 
                            VALUES ({placeholders})
                            ON CONFLICT ({pk}) DO NOTHING
                        """)
                    else:
                        stmt = text(f"INSERT INTO {table_name} ({cols_str}) VALUES ({placeholders})")
                    
                    # Convert row to dict
                    row_dict = dict(zip(columns, row))
                    
                    # Handle UUID strings
                    for key, value in row_dict.items():
                        if isinstance(value, str) and len(value) == 36 and '-' in value:
                            try:
                                import uuid
                                uuid.UUID(value)
                                # Keep as string for PostgreSQL UUID type
                            except ValueError:
                                pass
                    
                    try:
                        await pg_session.execute(stmt, row_dict)
                    except Exception as e:
                        print(f"   ⚠️  Row insert failed: {e}")
                        print(f"      Row: {row_dict}")
                        await pg_session.rollback()
                        # Continue with next row
                        continue
                
                await pg_session.commit()
                print(f"   ✅ {table_name} migrated")
        
        print("\n" + "=" * 60)
        print("✅ MIGRATION COMPLETE")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Verify data in PostgreSQL: SELECT * FROM tickets LIMIT 5;")
        print("2. Update Railway environment variables")
        print("3. Deploy and test")
        return True
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        sqlite_session.close()
        await pg_async_engine.dispose()


if __name__ == "__main__":
    success = asyncio.run(migrate())
    sys.exit(0 if success else 1)
