from datetime import datetime
from pydantic import BaseModel, Field, IPvAnyAddress


class CDMEvent(BaseModel):
    ts: datetime  # event timestamp (UTC)
    src_ip: IPvAnyAddress | None = None
    dest_ip: IPvAnyAddress | None = None
    src_port: int | None = Field(None, ge=0, le=65535)
    dest_port: int | None = Field(None, ge=0, le=65535)
    protocol: str | None = None  # "TCP", "UDP", …
    event_type: str  #"connection_attempt"
    user: str | None = None
    device_id: str | None = None
    message: str | None = None
