
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.user import User
from app.schemas.project import ProjectCreate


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
        Project.company_id == current_user.company_id
    ).order_by(Project.created_at.desc()).all()

    return projects
