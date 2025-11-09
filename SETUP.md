# 🚀 Setup Guide - AI Tech Stack Advisor

This guide will walk you through setting up the AI Tech Stack Advisor from scratch.

## 📋 Prerequisites

Before you begin, make sure you have:

- **Python 3.9+** installed ([Download here](https://www.python.org/downloads/))
- **Anthropic API Key** (Claude AI) - [Get one here](https://console.anthropic.com/)
- **Google Cloud Account** (for Sheets API) - [Sign up here](https://console.cloud.google.com/)
- A code editor (VS Code, PyCharm, etc.)
- Terminal/Command Prompt

## 🎯 Step-by-Step Setup

### Step 1: Get Your Anthropic API Key

1. Go to [https://console.anthropic.com/](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Click "Create Key"
5. Copy your API key (starts with `sk-ant-...`)
6. **Save it somewhere safe** - you'll need it in Step 4

**Cost:** Claude API has a free tier with credits. For this MVP, expect ~$1-5 of usage.

---

### Step 2: Set Up Google Sheets Database

#### 2.1: Create a Google Sheet

1. Go to [Google Sheets](https://sheets.google.com)
2. Create a new spreadsheet
3. Name it "Tech Stack Database"
4. Copy the **Sheet ID** from the URL:
   ```
   https://docs.google.com/spreadsheets/d/{THIS_IS_YOUR_SHEET_ID}/edit
   ```

#### 2.2: Add Data to Your Sheet

1. In the first row, add these column headers **exactly**:
   ```
   name | category | pricing_free | pricing_starter | pricing_pro | use_cases | learning_curve | integration_capabilities | best_for
   ```

2. Copy the data from `data/tech_stack_template.csv` into your sheet

**Quick way:**
- Open `data/tech_stack_template.csv`
- Select all (Ctrl+A / Cmd+A)
- Copy (Ctrl+C / Cmd+C)
- Paste into your Google Sheet starting at cell A1

#### 2.3: Set Up Google Sheets API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable Google Sheets API:
   - Click "Enable APIs and Services"
   - Search for "Google Sheets API"
   - Click Enable

4. Create Service Account Credentials:
   - Go to "Credentials" in left sidebar
   - Click "Create Credentials" → "Service Account"
   - Give it a name (e.g., "tech-stack-advisor")
   - Click "Create and Continue"
   - Skip optional steps, click "Done"

5. Create and Download JSON Key:
   - Click on the service account you just created
   - Go to "Keys" tab
   - Click "Add Key" → "Create New Key"
   - Choose JSON format
   - Click "Create"
   - **Save the downloaded JSON file** - you'll need it in Step 4

6. Share Your Google Sheet:
   - Open your Google Sheet from Step 2.1
   - Click "Share"
   - Copy the email from the JSON file (`client_email` field)
   - Paste it in the share dialog
   - Give "Editor" permissions
   - Click "Send"

---

### Step 3: Install Python Dependencies

1. Open terminal and navigate to the project directory:
   ```bash
   cd Claude_MVP/backend
   ```

2. Create a virtual environment (recommended):
   ```bash
   # On macOS/Linux:
   python3 -m venv venv
   source venv/bin/activate

   # On Windows:
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

   This installs:
   - FastAPI (web framework)
   - Anthropic (Claude AI)
   - gspread (Google Sheets)
   - And other utilities

---

### Step 4: Configure Environment Variables

1. Create a `.env` file in the `backend` folder:
   ```bash
   # In backend folder
   cp .env.example .env
   ```

2. Edit `.env` with your actual values:

   ```bash
   # Claude API Configuration
   ANTHROPIC_API_KEY=sk-ant-your-actual-key-here

   # Google Sheets Configuration
   GOOGLE_SHEETS_CREDENTIALS_FILE=/full/path/to/your/credentials.json
   TECH_STACK_SHEET_ID=your-sheet-id-from-step-2

   # API Configuration (defaults are fine)
   API_HOST=0.0.0.0
   API_PORT=8000
   DEBUG=True

   # Frontend URL (defaults are fine)
   FRONTEND_URL=http://localhost:3000

   # Agent Configuration (defaults are fine)
   DEFAULT_MODEL=claude-3-5-sonnet-20241022
   MAX_TOKENS=4096
   TEMPERATURE=0.7
   ```

**Important paths:**
- `GOOGLE_SHEETS_CREDENTIALS_FILE`: Full absolute path to your downloaded JSON file
  - **macOS/Linux:** `/Users/yourname/Downloads/credentials.json`
  - **Windows:** `C:\Users\YourName\Downloads\credentials.json`

---

### Step 5: Test the Backend

1. Make sure you're in the `backend` folder with venv activated

2. Start the FastAPI server:
   ```bash
   uvicorn app.main:app --reload
   ```

3. You should see:
   ```
   🚀 TECH STACK ADVISOR - Starting Up
   ✅ Environment variables loaded
   ✅ AI agents initialized and ready
   ✅ Connected to Google Sheets (16 tools loaded)
   ✅ Server ready!
   ```

4. Test the API:
   - Open browser to: http://localhost:8000
   - You should see a welcome message
   - Visit http://localhost:8000/docs for interactive API documentation
   - Try the `/api/tools` endpoint to verify Google Sheets connection

**Troubleshooting:**
- ❌ "ANTHROPIC_API_KEY not found" → Check `.env` file
- ❌ "Error connecting to Google Sheets" → Verify credentials file path and sheet sharing
- ❌ "No module named 'app'" → Make sure you're in the `backend` folder

---

### Step 6: Run the Frontend

1. Open a **new terminal window** (keep backend running)

2. Navigate to frontend folder:
   ```bash
   cd Claude_MVP/frontend
   ```

3. Start a simple HTTP server:

   **Option 1 - Python 3:**
   ```bash
   python3 -m http.server 3000
   ```

   **Option 2 - Python 2:**
   ```bash
   python -m SimpleHTTPServer 3000
   ```

   **Option 3 - Node.js (if installed):**
   ```bash
   npx http-server -p 3000
   ```

4. Open browser to: **http://localhost:3000**

---

### Step 7: Test the Complete Flow

1. Fill out the skill assessment form
2. Describe a product idea (e.g., "I want to build a task management app")
3. Click "Generate My Tech Stack Recommendation"
4. Wait 30-60 seconds while the AI agents work
5. See your personalized recommendation!

**What happens behind the scenes:**
1. Frontend sends request to backend (POST `/api/recommend`)
2. Directory Agent queries Google Sheets and filters relevant tools
3. Architect Agent analyzes and creates strategy
4. Learning Agent curates tutorials
5. Cost Agent calculates expenses
6. Results returned and displayed

---

## 🎓 Understanding the Architecture

### Backend Flow
```
User Request
    ↓
FastAPI Endpoint (/api/recommend)
    ↓
Orchestrator
    ↓
┌─────────────────────┐
│  Directory Agent    │ ← Queries Google Sheets
│  Architect Agent    │ ← Creates strategy
│  Learning Agent     │ ← Curates tutorials
│  Cost Agent         │ ← Calculates costs
└─────────────────────┘
    ↓
Combined Recommendation
    ↓
JSON Response
```

### Agent Responsibilities

**Directory Agent:**
- Fetches all tools from Google Sheets
- Uses Claude to filter relevant ones based on product idea
- Returns 5-10 curated tools

**Architect Agent:**
- Receives curated tools
- Selects best 3-6 for the specific MVP
- Creates implementation roadmap
- Estimates timeline

**Learning Agent:**
- Takes recommended stack
- Curates tutorials matching skill level
- Suggests learning path/order

**Cost Agent:**
- Analyzes pricing for each tool
- Recommends appropriate tier (free/starter/pro)
- Calculates monthly/annual costs
- Provides optimization tips

---

## 🔧 Common Issues & Solutions

### Issue: "Module not found" errors
**Solution:** Make sure virtual environment is activated and dependencies installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Issue: API calls fail with 401 Unauthorized
**Solution:** Check Anthropic API key in `.env` file. Make sure it starts with `sk-ant-`

### Issue: Google Sheets returns empty data
**Solutions:**
1. Verify sheet is shared with service account email
2. Check `TECH_STACK_SHEET_ID` in `.env` is correct
3. Ensure credentials.json path is absolute, not relative

### Issue: CORS errors in browser console
**Solution:** Make sure backend is running on port 8000 and frontend on 3000

### Issue: Frontend can't reach backend
**Solution:** Check `API_BASE_URL` in `frontend/js/app.js` matches your backend URL

---

## 📚 Next Steps & Enhancements

Now that your MVP is running, here are ways to extend it:

### Phase 2 Enhancements
1. **Add more tools** to Google Sheets (aim for 50-100)
2. **User authentication** - save recommendations to user accounts
3. **Real YouTube API integration** - fetch actual tutorials
4. **Migrate to Supabase** - more scalable than Google Sheets
5. **Add ratings** - let users rate recommendations
6. **Export to PDF** - professional-looking reports
7. **Multiple options** - show 2-3 alternative stacks

### Phase 3 - Production Ready
1. **React frontend** - better state management
2. **User dashboard** - save multiple projects
3. **Community features** - share recommendations
4. **Advanced filtering** - by budget, timeline, etc.
5. **Deploy to cloud** - Vercel (frontend) + Railway/Render (backend)

---

## 💡 Learning Concepts

### Concepts You Just Learned

1. **Multi-Agent AI Systems** - Specialized agents working together
2. **REST APIs** - How frontend and backend communicate
3. **FastAPI** - Modern Python web framework
4. **Environment variables** - Secure configuration management
5. **Pydantic models** - Data validation with Python types
6. **Google Sheets as database** - Rapid prototyping
7. **CORS** - Cross-Origin Resource Sharing
8. **Async/await** - Asynchronous programming in Python

### Files to Study

| File | What it teaches |
|------|----------------|
| `backend/app/models/schemas.py` | Data modeling with Pydantic |
| `backend/app/agents/base_agent.py` | Object-oriented programming, inheritance |
| `backend/app/services/orchestrator.py` | Workflow orchestration |
| `backend/app/main.py` | FastAPI routes and endpoints |
| `frontend/js/app.js` | Async JavaScript, fetch API |

---

## 🤝 Getting Help

If you run into issues:

1. **Check the logs** - Backend terminal shows detailed error messages
2. **Browser console** - Frontend issues show here (F12)
3. **API documentation** - http://localhost:8000/docs
4. **Test endpoints individually** - Use `/api/health` and `/api/tools`

---

## ✅ Success Checklist

- [ ] Python 3.9+ installed
- [ ] Anthropic API key obtained
- [ ] Google Sheet created with data
- [ ] Google Sheets API enabled
- [ ] Service account created
- [ ] Credentials JSON downloaded
- [ ] Sheet shared with service account
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file configured
- [ ] Backend starts without errors
- [ ] Frontend loads in browser
- [ ] Can fetch tools from `/api/tools`
- [ ] Complete recommendation flow works

---

**Congratulations!** 🎉 You've built a fully functional AI-powered tech stack advisor!

You now have a working multi-agent AI system that helps people make better technology decisions. This is a real, useful application that demonstrates modern full-stack development.

Keep building! 🚀
