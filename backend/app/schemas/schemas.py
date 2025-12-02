from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# ===== User Schemas =====
class UserBase(BaseModel):
    name: str
    email: str

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# ===== Order Schemas =====
class OrderBase(BaseModel):
    order_id: str
    status: str = "pending"
    description: Optional[str] = None
    estimated_delivery: Optional[datetime] = None

class OrderCreate(OrderBase):
    user_id: int

class OrderResponse(OrderBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ===== Ticket Schemas =====
class TicketBase(BaseModel):
    issue: str
    status: str = "open"

class TicketCreate(TicketBase):
    user_id: int
    order_id: Optional[int] = None

class TicketResponse(TicketBase):
    id: int
    ticket_id: str
    user_id: int
    order_id: Optional[int] = None
    is_escalated: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ===== Chat Schemas =====
class ChatRequest(BaseModel):
    message: str
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    user_email: Optional[str] = None

class ChatResponse(BaseModel):
    reply: str
    ticket_id: Optional[str] = None
    action_taken: Optional[str] = None

# ===== Conversation Log Schemas =====
class ConversationLogResponse(BaseModel):
    id: int
    user_message: str
    bot_reply: str
    tool_used: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True