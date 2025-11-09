# 🤖 AI-Powered Tech Stack Advisor

An intelligent web application that helps aspiring builders discover the perfect tech stack for their MVP ideas.

## 🎯 What Does This App Do?

Users describe their product idea (e.g., "I want to build a food delivery app"), and our AI agents analyze it to recommend:
1. **Best tech stack** tailored to their skill level
2. **Step-by-step implementation roadmap**
3. **Curated learning resources** (YouTube tutorials)
4. **Total cost breakdown** for the MVP

## 🏗️ Architecture Overview

### Multi-Agent System
We use 4 specialized AI agents that work together:

1. **Directory Agent** - Retrieves relevant tools from our tech stack database
2. **Architect Agent** - Analyzes the idea and creates implementation strategy
3. **Learning Agent** - Curates tutorials based on stack + skill level
4. **Cost Agent** - Calculates monthly costs for recommended tools

### Tech Stack
- **Backend**: FastAPI (Python) - Modern, async, with auto-generated API docs
- **Frontend**: HTML + Tailwind CSS + Vanilla JavaScript (simple, then scalable)
- **AI**: Claude API (Anthropic) for intelligent recommendations
- **Database**: Google Sheets (MVP) → Supabase (future)
- **Authentication**: Will add later (Clerk/Supabase Auth)

## 📁 Project Structure

```
Claude_MVP/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application
│   │   ├── agents/                 # AI agent implementations
│   │   │   ├── base_agent.py       # Base class for all agents
│   │   │   ├── directory_agent.py  # Tech stack retrieval
│   │   │   ├── architect_agent.py  # Strategy & recommendations
│   │   │   ├── learning_agent.py   # Tutorial curation
│   │   │   └── cost_agent.py       # Cost calculations
│   │   ├── services/
│   │   │   ├── sheets_service.py   # Google Sheets integration
│   │   │   └── orchestrator.py     # Coordinates all agents
│   │   └── models/
│   │       └── schemas.py          # Pydantic models
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   └── js/app.js
└── data/
    └── tech_stack_template.csv     # Reference for Google Sheets
```

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Anthropic API key (Claude)
- Google Cloud credentials (for Sheets API)

### Installation

1. **Clone the repository**
```bash
git clone <repo-url>
cd Claude_MVP
```

2. **Set up Python virtual environment**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys
```

5. **Run the backend**
```bash
uvicorn app.main:app --reload
# API will be available at http://localhost:8000
# Interactive docs at http://localhost:8000/docs
```

6. **Open the frontend**
```bash
# Open frontend/index.html in your browser
# Or use a simple HTTP server:
cd ../frontend
python -m http.server 3000
```

## 📚 Learning Resources

This project is designed for learning. Each component includes:
- **Code comments** explaining WHY, not just WHAT
- **Architecture decisions** documented
- **Best practices** highlighted

## 🗺️ Development Roadmap

### Phase 1: MVP (Current)
- [x] Project structure
- [ ] Google Sheets database with 15 tools
- [ ] All 4 AI agents working
- [ ] Basic skill assessment
- [ ] Simple dashboard
- [ ] End-to-end user flow

### Phase 2: Enhancements
- [ ] Multiple tech stack options
- [ ] User authentication
- [ ] Save recommendations
- [ ] More detailed cost breakdown
- [ ] Community ratings

### Phase 3: Scale
- [ ] Migrate to Supabase
- [ ] Add more tools (100+)
- [ ] React frontend
- [ ] Advanced filtering
- [ ] Export recommendations as PDF

## 🤝 Contributing

This is a learning project! Feel free to:
- Suggest improvements
- Add new tools to the database
- Enhance agent prompts
- Improve the UI/UX

## 📄 License

MIT License - Feel free to learn from and build upon this project!
