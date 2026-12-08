from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, StringConstraints
from sqlalchemy import select

from .auth import DB, CurrentUser
from .db import Membership, Repository, Workspace

router = APIRouter(prefix="/api/v1")


class WorkspaceInput(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class WorkspaceInfo(BaseModel):
    id: UUID
    name: str
    role: Literal["owner", "member"]


class RepoInfo(BaseModel):
    id: UUID
    full_name: str


@router.post("/workspaces", status_code=201)
async def create(data: WorkspaceInput, user: CurrentUser, db: DB) -> WorkspaceInfo:
    workspace = Workspace(name=data.name)
    db.add(workspace)
    await db.flush()
    db.add(Membership(workspace_id=workspace.id, user_id=user.id, role="owner"))
    await db.commit()
    return WorkspaceInfo(id=workspace.id, name=workspace.name, role="owner")


@router.get("/workspaces")
async def list_workspaces(user: CurrentUser, db: DB) -> list[WorkspaceInfo]:
    rows = await db.execute(
        select(Workspace.id, Workspace.name, Membership.role)
        .join(Membership)
        .where(Membership.user_id == user.id)
        .order_by(Workspace.name, Workspace.id)
    )
    return [WorkspaceInfo.model_validate(row) for row in rows.mappings()]


@router.get("/workspaces/{workspace_id}/repositories")
async def workspace_repositories(workspace_id: UUID, user: CurrentUser, db: DB) -> list[RepoInfo]:
    member = await db.get(Membership, (workspace_id, user.id))
    if not member:
        raise HTTPException(404, "workspace_unavailable")
    rows = await db.execute(
        select(Repository.id, Repository.full_name)
        .join(Membership, Membership.workspace_id == Repository.workspace_id)
        .where(Repository.workspace_id == workspace_id, Membership.user_id == user.id)
        .order_by(Repository.full_name)
    )
    return [RepoInfo.model_validate(row) for row in rows.mappings()]


@router.get("/repositories/{repo_id}")
async def repository(repo_id: UUID, user: CurrentUser, db: DB) -> RepoInfo:
    row = (
        (
            await db.execute(
                select(Repository.id, Repository.full_name)
                .join(Membership, Membership.workspace_id == Repository.workspace_id)
                .where(Repository.id == repo_id, Membership.user_id == user.id)
            )
        )
        .mappings()
        .one_or_none()
    )
    if row is None:
        raise HTTPException(404, "repository_unavailable")
    return RepoInfo.model_validate(row)
