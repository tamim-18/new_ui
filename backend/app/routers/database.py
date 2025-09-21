from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from ..database import get_db
from ..models.user import User
from ..models.branch import Branch
from ..models.order import Order

router = APIRouter(prefix="/api/database", tags=["database"])


@router.get("/test")
def test_database_connection(db: Session = Depends(get_db)):
    """Test database connection and basic queries"""
    try:
        # Test basic connection
        result = db.execute(text("SELECT 1 as test"))
        test_result = result.scalar()
        
        # Test user count
        user_count_result = db.execute(text("SELECT COUNT(*) FROM users"))
        user_count = user_count_result.scalar()
        
        # Test branch count
        branch_count_result = db.execute(text("SELECT COUNT(*) FROM branch"))
        branch_count = branch_count_result.scalar()
        
        # Test order count
        order_count_result = db.execute(text("SELECT COUNT(*) FROM orders"))
        order_count = order_count_result.scalar()
        
        return {
            "status": "success",
            "message": "Database connection successful",
            "data": {
                "connection_test": test_result,
                "user_count": user_count,
                "branch_count": branch_count,
                "order_count": order_count
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Database connection failed: {str(e)}"
        }


@router.get("/tables")
def list_tables(db: Session = Depends(get_db)):
    """List all tables in the database"""
    try:
        result = db.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """))
        tables = [row[0] for row in result.fetchall()]
        
        return {
            "status": "success",
            "tables": tables,
            "count": len(tables)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to list tables: {str(e)}"
        }
