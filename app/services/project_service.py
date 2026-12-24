
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectReplace, ProjectUpdate


def create_project(
    db: Session,
    data: ProjectCreate,
    current_user: User
):
    project = Project(
        company_id=current_user.company_id,
        name=data.name,
        description=data.description,
        environment=data.environment
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return project


def get_company_projects(
    db: Session,
    current_user: User
):
    projects = db.query(Project).filter(
        Project.company_id == current_user.company_id,
        Project.deleted_at.is_(None)
    ).order_by(Project.created_at.desc()).all()

    return projects


def get_company_project_by_id(
    db: Session,
    project_id: UUID,
    current_user: User
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.company_id == current_user.company_id,
        Project.deleted_at.is_(None)
    ).first()

    return project


def update_company_project(
    db: Session,
    project_id: UUID,
    data: ProjectUpdate | ProjectReplace,
    current_user: User
):
    # Reuses the company-scoped lookup, so another company's project is never found
    project = get_company_project_by_id(db, project_id, current_user)

    if project is None:
        return None

    # exclude_unset=True keeps only the fields the client actually sent
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(project, field, value)

    db.commit()
    db.refresh(project)

    return project


def delete_company_project(
    db: Session,
    project_id: UUID,
    current_user: User
):
    project = get_company_project_by_id(db, project_id, current_user)

    if project is None:
        return False

    # Soft delete: mark the project as deleted instead of removing the row,
    # so its monitoring data (logs, incidents) is never lost.
    # Stored as naive UTC to match the existing created_at column.
    project.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()

    return True
