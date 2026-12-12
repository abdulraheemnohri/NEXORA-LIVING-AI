from pydantic import BaseModel,Field
class ChatRequest(BaseModel):
    message: str = Field(min_length=1,max_length=12000)
    conversation_id: str = Field(default="default",min_length=1,max_length=100)
class ChatResponse(BaseModel):
    conversation_id: str
    response: str
    model: str
    mode: str
