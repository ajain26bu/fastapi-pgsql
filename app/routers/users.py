from fastapi import APIRouter, HTTPException, Query, Path
from typing import List, Optional
from app.models import UserCreate, UserResponse, UserUpdate, UserListResponse
from app.database import get_db_connection
import psycopg
from datetime import datetime

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate):
    """
    Create a new user.
    
    - **name**: User's full name (required)
    - **email**: User's email address (required, must be unique)
    - **age**: User's age (required, must be between 1 and 149)
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO users (name, email, age) 
                    VALUES (%s, %s, %s) 
                    RETURNING id, name, email, age, created_at, updated_at, is_active
                """, (user.name, user.email, user.age))
                
                result = cur.fetchone()
                if not result:
                    raise HTTPException(status_code=500, detail="Failed to create user")
                
                return UserResponse(
                    id=result[0],
                    name=result[1],
                    email=result[2],
                    age=result[3],
                    created_at=result[4],
                    updated_at=result[5],
                    is_active=result[6]
                )
    except psycopg.IntegrityError as e:
        error_msg = str(e)
        if "email" in error_msg:
            raise HTTPException(status_code=400, detail="Email already exists")
        elif "age" in error_msg:
            raise HTTPException(status_code=400, detail="Age must be between 1 and 149")
        else:
            raise HTTPException(status_code=400, detail="Invalid data provided")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/", response_model=UserListResponse)
async def get_users(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    active_only: bool = Query(True, description="Filter by active users only"),
    search: Optional[str] = Query(None, description="Search in name or email")
):
    """
    Get list of users with pagination and filtering.
    
    - **page**: Page number (default: 1)
    - **size**: Number of users per page (default: 10, max: 100)
    - **active_only**: Show only active users (default: true)
    - **search**: Search in user name or email
    """
    try:
        offset = (page - 1) * size
        
        # Build the WHERE clause
        where_conditions = []
        params = []
        
        if active_only:
            where_conditions.append("is_active = %s")
            params.append(True)
        
        if search:
            where_conditions.append("(name ILIKE %s OR email ILIKE %s)")
            search_param = f"%{search}%"
            params.extend([search_param, search_param])
        
        print(where_conditions, params)  # Debugging line
        
        where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
        
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # Get total count
                count_query = f"SELECT COUNT(*) FROM users {where_clause}"
                cur.execute(count_query, params)
                total = cur.fetchone()[0]
                
                # Get users
                query = f"""
                    SELECT id, name, email, age, created_at, updated_at, is_active 
                    FROM users {where_clause}
                    ORDER BY created_at DESC 
                    LIMIT %s OFFSET %s
                """
                cur.execute(query, params + [size, offset])
                results = cur.fetchall()
                
                users = [
                    UserResponse(
                        id=row[0],
                        name=row[1],
                        email=row[2],
                        age=row[3],
                        created_at=row[4],
                        updated_at=row[5],
                        is_active=row[6]
                    ) for row in results
                ]
                
                return UserListResponse(
                    users=users,
                    total=total,
                    page=page,
                    size=size
                )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int = Path(..., description="User ID")):
    """
    Get a specific user by ID.
    
    - **user_id**: The ID of the user to retrieve
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT id, name, email, age, created_at, updated_at, is_active 
                    FROM users 
                    WHERE id = %s AND is_active = true
                """, (user_id,))
                
                result = cur.fetchone()
                if result is None:
                    raise HTTPException(status_code=404, detail="User not found")
                
                return UserResponse(
                    id=result[0],
                    name=result[1],
                    email=result[2],
                    age=result[3],
                    created_at=result[4],
                    updated_at=result[5],
                    is_active=result[6]
                )

                
    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int = Path(..., description="User ID"),
    user_update: UserUpdate = ...
):
    """
    Update a user's information.
    
    - **user_id**: The ID of the user to update
    - **user_update**: Fields to update (only provided fields will be updated)
    """
    # Build dynamic update query
    update_fields = []
    update_values = []
    
    if user_update.name is not None:
        update_fields.append("name = %s")
        update_values.append(user_update.name)
    
    if user_update.email is not None:
        update_fields.append("email = %s")
        update_values.append(user_update.email)
    
    if user_update.age is not None:
        update_fields.append("age = %s")
        update_values.append(user_update.age)
    
    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # Check if user exists and is active
                cur.execute("SELECT id FROM users WHERE id = %s AND is_active = true", (user_id,))
                if not cur.fetchone():
                    raise HTTPException(status_code=404, detail="User not found")
                
                # Update user
                query = f"""
                    UPDATE users 
                    SET {', '.join(update_fields)} 
                    WHERE id = %s 
                    RETURNING id, name, email, age, created_at, updated_at, is_active
                """
                update_values.append(user_id)
                
                cur.execute(query, update_values)
                result = cur.fetchone()
                
                return UserResponse(
                    id=result[0],
                    name=result[1],
                    email=result[2],
                    age=result[3],
                    created_at=result[4],
                    updated_at=result[5],
                    is_active=result[6]
                )
    except psycopg.IntegrityError as e:
        error_msg = str(e)
        if "email" in error_msg:
            raise HTTPException(status_code=400, detail="Email already exists")
        elif "age" in error_msg:
            raise HTTPException(status_code=400, detail="Age must be between 1 and 149")
        else:
            raise HTTPException(status_code=400, detail="Invalid data provided")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.delete("/{user_id}")
async def delete_user(user_id: int = Path(..., description="User ID")):
    """
    Soft delete a user (set is_active to false).
    
    - **user_id**: The ID of the user to delete
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE users 
                    SET is_active = false 
                    WHERE id = %s AND is_active = true
                """, (user_id,))
                
                if cur.rowcount == 0:
                    raise HTTPException(status_code=404, detail="User not found")
                
                return {"message": f"User {user_id} deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/{user_id}/reactivate")
async def reactivate_user(user_id: int = Path(..., description="User ID")):
    """
    Reactivate a soft-deleted user.
    
    - **user_id**: The ID of the user to reactivate
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE users 
                    SET is_active = true 
                    WHERE id = %s AND is_active = false
                """, (user_id,))
                
                if cur.rowcount == 0:
                    raise HTTPException(status_code=404, detail="User not found or already active")
                
                return {"message": f"User {user_id} reactivated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/stats/statistics", response_model=List[dict])
async def get_user_statistics():
    """
    Get user statistics (e.g., count by age groups).
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        CASE
                            WHEN age < 18 THEN '0-17'
                            WHEN age < 30 THEN '18-29'
                            WHEN age < 40 THEN '30-39'
                            WHEN age < 50 THEN '40-49'
                            WHEN age < 60 THEN '50-59'
                            ELSE '60+'
                        END AS age_group,
                        COUNT(*) AS count
                    FROM users
                    WHERE is_active = true
                    GROUP BY age_group
                """)
                results = cur.fetchall()
                return [{"age_group": row[0], "count": row[1]} for row in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
