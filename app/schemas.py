from pydantic import BaseModel, Field, field_validator
from typing import Optional
import re
from datetime import datetime


E164_REGEX = re.compile(r"^\+[1-9]\d{1,14}$")


class WebhookMessage(BaseModel):
    message_id: str = Field(..., min_length=1)
    from_msisdn: str = Field(..., alias="from")
    to_msisdn: str = Field(..., alias="to")
    ts: str
    text: Optional[str] = Field(None, max_length=4096)

    @field_validator("from_msisdn", "to_msisdn")
    @classmethod
    def validate_msisdn(cls, v):
        if not E164_REGEX.match(v):
            raise ValueError("invalid phone number format")
        return v

    @field_validator("ts")
    @classmethod
    def validate_ts(cls, v):
        try:
            datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            raise ValueError("invalid timestamp format")
        return v
