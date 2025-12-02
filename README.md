# 🤖 Customer Support AI Agent

An intelligent customer support system powered by Google Gemini AI with React frontend and FastAPI backend.

## 🌟 Features

- **AI-Powered Chat** - Natural language conversations with Gemini AI
- **Order Status Tracking** - Customers can check their order status
- **Support Tickets** - Automated ticket creation for issues
- **Human Escalation** - Seamless escalation to human support
- **Conversation Logging** - All interactions are logged in database
- **Real-time Updates** - WebSocket-ready architecture

## 🛠️ Tech Stack

**Backend:**
- Python 3.13
- FastAPI
- SQLAlchemy (ORM)
- SQLite (Database)
- Google Gemini AI API

**Frontend:**
- React 18
- CSS3 with animations
- Responsive design

## 📋 Prerequisites

- Python 3.9+
- Node.js 14+
- Google Gemini API key (free at https://aistudio.google.com)

## 🚀 Quick Start

### 1. Clone & Setup

```bash
git clone <your-repo-url>
cd customer-support-agent
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
cp .env.example .env

# Edit .env and add your Gemini API key
# OPENAI_API_KEY=AIzaSy_YOUR_KEY_HERE
```

### 3. Start Backend Server

```bash
python -m uvicorn app.main:app --reload
```

Backend runs on: `http://localhost:8000`
API Docs: `http://localhost:8000/docs`

### 4. Frontend Setup (in new terminal)

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend runs on: `http://localhost:3000`

## 📚 Project Structure

```
customer-support-agent/
├── backend/
│   ├── app/
│   │   ├── config/          # Configuration (settings.py)
│   │   ├── models/          # Database models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # Business logic
│   │   ├── database/        # Database setup
│   │   └── main.py          # FastAPI app
│   ├── requirements.txt      # Python dependencies
│   ├── .env.example          # Environment template
│   └── support_agent.db      # SQLite database (auto-created)
│
├── frontend/
│   ├── src/
│   │   ├── ChatInterface.jsx # Chat component
│   │   ├── ChatInterface.css # Styling
│   │   ├── App.js            # Main app
│   │   └── index.js          # Entry point
│   ├── package.json          # Node dependencies
│   └── public/               # Static files
│
├── .gitignore                # Git ignore rules
└── README.md                 # This file
```

## 🔑 Environment Variables

Create a `.env` file in the `backend/` folder:

```
OPENAI_API_KEY=your_gemini_api_key_here
DATABASE_URL=sqlite:///./support_agent.db
ENVIRONMENT=development
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

⚠️ **Never commit `.env` to GitHub!** Use `.env.example` as a template.

## 💬 How to Use

### Chat with the AI Agent

1. Go to `http://localhost:3000`
2. Enter your name and email
3. Start chatting:

**Check Order Status:**
```
"Where is my order ORD-001?"
```

**Report an Issue:**
```
"My order arrived damaged"
```

**Escalate to Human:**
```
"I need to speak with someone now!"
```

## 🗄️ Database

### Sample Data Included

The database is auto-seeded with:
- **Users**: John Doe (john@example.com)
- **Orders**: ORD-001, ORD-002, ORD-003
- **Tickets**: Created dynamically

### Models

- **Users** - Customer profiles
- **Orders** - Order information and status
- **Tickets** - Support tickets
- **ConversationLogs** - Chat history

## 🔌 API Endpoints

### Chat Endpoint
```
POST /chat
Content-Type: application/json

{
  "message": "Where is my order?",
  "user_name": "John",
  "user_email": "john@example.com"
}
```

Response:
```json
{
  "reply": "Your order ORD-001 is shipped...",
  "ticket_id": null,
  "action_taken": "get_order_status"
}
```

### Health Check
```
GET /health
```

### API Documentation
```
GET /docs (Swagger UI)
GET /redoc (ReDoc)
```

## 🛠️ Development

### Run Tests
```bash
cd backend
pytest
```

### View Database
Use **DB Browser for SQLite**: https://sqlitebrowser.org/

Or via Python:
```python
from app.database.database import SessionLocal
from app.models.models import Order

db = SessionLocal()
orders = db.query(Order).all()
for order in orders:
    print(f"{order.order_id}: {order.status}")
```

## 📝 Features Coming Soon

- [ ] Multi-language support
- [ ] Advanced analytics dashboard
- [ ] Integration with real payment systems
- [ ] Mobile app
- [ ] Voice support

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## 👨‍💻 Author

**Farah Sherry**
- GitHub: [@farahsherry](https://github.com/farahsherry)
- Email: sherrycarah@gmail.com

## 📞 Support

For issues or questions:
1. Check existing GitHub issues
2. Open a new issue with details
3. Include error messages and steps to reproduce

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Google Gemini API Docs](https://ai.google.dev/)