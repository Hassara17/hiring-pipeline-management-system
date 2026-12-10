
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ApplicationHistoryResponse(BaseModel):
    id: int
    application_id: int

    actor_id: int
    actor_name: str
    actor_email: str

    event_type: str

    old_stage: str | None = None
    new_stage: str | None = None

    description: str
    created_at: datetime

    # Populated for feedback events
    feedback_rating: int | None = None
    feedback_comments: str | None = None

    model_config = ConfigDict(from_attributes=True)
