from fastapi import APIRouter, HTTPException, Query, Path
from typing import List, Optional
from app.models import ProjectCreate, ProjectResponse, ProjectUpdate
from app.database import get_db_connection
import psycopg
from datetime import datetime


router = APIRouter(prefix="/projects", tags=["projects"])

@router.post("/", response_model=ProjectResponse, status_code=201)
async def create_project(project: ProjectCreate):
    """
    Create a new project.
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO projects (title, description, owner_id)
                    VALUES (%s, %s, %s)
                    RETURNING id, title, description, owner_id, created_at, is_active
                """, (project.title, project.description, project.owner_id))

                result = cur.fetchone()
                if not result:
                    raise HTTPException(status_code=500, detail="Failed to create project")

                return ProjectResponse(
                    id=result[0],
                    title=result[1],
                    description=result[2],
                    owner_id=result[3],
                    created_at=result[4],
                    is_active=result[5]
                )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/", response_model=List[ProjectResponse])
async def get_projects(
    active_only: Optional[bool] = Query(True, description="Filter to only active projects")
):
    """
    Get a list of projects for a specific project.
    """
    try:

        # Build the WHERE clause
        where_conditions = []
        params = []

        if active_only:
            where_conditions.append("is_active = %s")
            params.append(True)
        
        print(where_conditions, params)  # Debugging line
        where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""

        with get_db_connection() as conn:
            with conn.cursor() as cur:
                count_query = f"SELECT COUNT(*) FROM projects {where_clause}"
                cur.execute(count_query, params)
                total = cur.fetchone()[0]

                query = f"""
                    SELECT id, title, description, owner_id, created_at, is_active
                    FROM projects {where_clause}
                    ORDER BY created_at DESC
                    """
                cur.execute(query, params)
                results = cur.fetchall()

                if not results:
                    raise HTTPException(status_code=404, detail="No projects found")

                return [ProjectResponse(
                    id=row[0],
                    title=row[1],
                    description=row[2],
                    owner_id=row[3],
                    created_at=row[4],
                    is_active=row[5]
                ) for row in results]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int = Path(..., description="Project ID")):
    """
    Get a specific project by ID.
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT id, title, description, owner_id, created_at, is_active
                    FROM projects
                    WHERE id = %s
                """, (project_id,))

                result = cur.fetchone()
                if result is None:
                    raise HTTPException(status_code=404, detail="Project not found")

                return ProjectResponse(
                    id=result[0],
                    title=result[1],
                    description=result[2],
                    owner_id=result[3],
                    created_at=result[4],
                    is_active=result[5]
                )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int = Path(..., description="Project ID"),
    project_update: ProjectUpdate = ...
):
    """
    Update a specific project by ID.
    """

     # Build dynamic update query
    update_fields = []
    update_values = []
    if project_update.title is not None:
        update_fields.append("title = %s")
        update_values.append(project_update.title)
    if project_update.description is not None:
        update_fields.append("description = %s")
        update_values.append(project_update.description)
    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields to update")


    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # Check if project exists and is active
                cur.execute("SELECT id FROM projects WHERE id = %s AND is_active = true", (project_id,))
                if not cur.fetchone():
                    raise HTTPException(status_code=404, detail="Project not found")

                # Update project
                query = f"""
                    UPDATE projects
                    SET {', '.join(update_fields)}
                    WHERE id = %s
                    RETURNING id, title, description, owner_id, created_at, is_active
                """
                update_values.append(project_id)
                
                cur.execute(query, update_values)
                result = cur.fetchone()

                return ProjectResponse(
                    id=result[0],
                    title=result[1],
                    description=result[2],
                    owner_id=result[3],
                    created_at=result[4],
                    is_active=result[5]
                )
    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.delete("/{project_id}")
async def delete_project(project_id: int = Path(..., description="Project ID")):
    """
    Soft delete a specific project by ID.
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE projects
                    SET is_active = false
                    WHERE id = %s AND is_active = true
                """, (project_id,))

                if cur.rowcount == 0:
                    raise HTTPException(status_code=404, detail="Project not found")

                return {"message": f"Project {project_id} deleted successfully"}

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/{project_id}/restore")
async def restore_project(project_id: int = Path(..., description="Project ID")):
    """
    Restore a soft-deleted project by ID.
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE projects
                    SET is_active = true
                    WHERE id = %s AND is_active = false
                """, (project_id,))

                if cur.rowcount == 0:
                    raise HTTPException(status_code=404, detail="Project not found or already active")

                return {"message": f"Project {project_id} restored successfully"}
    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

