from uuid import UUID

from sqlalchemy import Select, select


def select_in_organization(model, organization_id: UUID) -> Select:
    """Base query for every business entity: it only sees rows of the given organization.

    `organization_id` must come from the authenticated user, never from the request.
    """
    return select(model).where(model.organization_id == organization_id)
