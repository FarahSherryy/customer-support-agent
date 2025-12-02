from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
import logging
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.database.database import init_db, get_db, SessionLocal
from app.schemas.schemas import ChatRequest, ChatResponse
from app.services.ai_agent import ai_agent
from app.models.models import ConversationLog

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Customer Support AI Agent",
    description="AI-powered customer support system with order status and ticket management",
    version="1.0.0"
)

# Configure CORS - allows frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    logger.info("🚀 Starting up application...")
    init_db()
    
    # Seed sample data
    from app.services.database_service import DatabaseService
    db = SessionLocal()
    DatabaseService.seed_sample_data(db)
    db.close()
    
    logger.info("✅ Database initialized and seeded!")

@app.get("/")
def read_root():
    """Root endpoint - API is running"""
    return {
        "message": "🤖 Customer Support AI Agent API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Main chat endpoint - processes customer messages through AI agent
    
    Request:
        - message: str (required) - Customer's message
        - user_id: int (optional) - Customer ID if logged in
        - user_name: str (optional) - Customer name
        - user_email: str (optional) - Customer email
    
    Response:
        - reply: str - Bot's response
        - ticket_id: str (optional) - Created ticket ID if applicable
        - action_taken: str (optional) - What action the bot took
    """
    
    logger.info(f"📨 Chat request: {request.message}")
    
    try:
        # Process through AI agent
        agent_response = ai_agent.chat(
            request.message,
            user_name=request.user_name,
            user_email=request.user_email
        )
        
        # Log conversation to database
        conversation_log = ConversationLog(
            user_id=request.user_id,
            user_message=request.message,
            bot_reply=agent_response["reply"],
            tool_used=agent_response["tool_used"]
        )
        db.add(conversation_log)
        db.commit()
        
        logger.info(f"✅ Chat response: {agent_response['reply']}")
        
        # Extract ticket_id safely
        action_data = agent_response.get("action_data")
        ticket_id = None
        if action_data and isinstance(action_data, dict):
            ticket_id = action_data.get("data", {}).get("ticket_id")
        
        return ChatResponse(
            reply=agent_response["reply"],
            ticket_id=ticket_id,
            action_taken=agent_response.get("tool_used")
        )
    
    except Exception as e:
        logger.error(f"❌ Error in chat endpoint: {str(e)}")
        return ChatResponse(
            reply="Sorry, I encountered an error. Please try again.",
            ticket_id=None,
            action_taken=None
        )

@app.get("/orders/{order_id}")
def get_order(order_id: str, db: Session = Depends(get_db)):
    """Get order status by order ID"""
    logger.info(f"🔍 Looking up order: {order_id}")
    
    # This will query actual database in next phase
    return {"order_id": order_id, "message": "Mock order data"}

@app.post("/tickets")
def create_ticket(request: ChatRequest, db: Session = Depends(get_db)):
    """Create a support ticket"""
    logger.info(f"🎫 Creating ticket for: {request.user_name}")
    
    return {"status": "success", "message": "Ticket created"}

if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )