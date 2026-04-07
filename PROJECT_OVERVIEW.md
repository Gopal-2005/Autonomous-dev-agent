# 🤖 Autonomous Dev Agent

An AI-powered system that builds complete software projects from natural language descriptions using multiple collaborative agents.

---

## 🎯 What Is This?

Give it a description of an application → It generates:
- ✅ Product Requirements Document (PM Agent)
- ✅ System Architecture & Design (Architect Agent)
- ✅ Production-ready Code (Coder Agent)
- ✅ Code Quality Review (Reviewer Agent)
- ✅ Comprehensive Test Suite (Tester Agent)
- ✅ Final Quality Assurance (Critic Agent)

**From idea to working code in 60-120 seconds.**

---

## 🚀 Features

- **6 Specialized AI Agents** - Each with unique expertise
- **Intelligent Routing** - Agents work together, retry on failure, rollback if needed
- **Type-Safe State** - Pydantic ensures data integrity throughout pipeline
- **Safe Code Execution** - E2B Sandbox isolates generated code
- **REST API** - FastAPI backend for integration
- **Web UI** - Streamlit dashboard for visualization
- **Docker Ready** - Deploy anywhere with docker-compose
- **Production Security** - API keys, CORS, session isolation, input validation

---

## 📊 Example

**Input:**
```
"Build a todo list application with user authentication and task management"
```

**Output (60-120 seconds):**
- Complete PRD with features and requirements
- System architecture with tech stack
- 5+ production-ready Python files
- API endpoint specifications
- Database schema
- Comprehensive test suite
- Code quality report
- Final approval/rejection

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Orchestration** | LangGraph (multi-agent routing) |
| **LLM** | Google Gemini 2.5 Flash |
| **Backend** | FastAPI |
| **Frontend** | Streamlit |
| **State Management** | Pydantic |
| **Code Sandbox** | E2B |
| **Containerization** | Docker |
| **Testing** | pytest |

---

## 📁 Project Structure

```
agents/              # 6 AI agent implementations
graph/               # LangGraph orchestration (nodes, edges, routing)
api/                 # FastAPI backend
ui/                  # Streamlit web interface
tools/               # Code execution, file generation, validation
tests/               # Test suite
config.py            # Configuration
main.py              # CLI entry point
requirements.txt     # Dependencies
Dockerfile           # Container definition
docker-compose.yml   # Multi-service orchestration
```

---

## 🚀 Quick Start

### 1. Clone & Setup
```bash
git clone <repo>
cd autonomous-dev-agent

# Setup (Windows)
.\setup.bat

# OR Setup (Linux/Mac)
chmod +x setup.sh
./setup.sh

# OR Manual Setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure API Keys
```bash
# Copy template
cp .env.example .env

# Edit .env with your keys
# GEMINI_API_KEY=your_key_here
# E2B_API_KEY=your_key_here
```

### 3. Run

**Option A: Web UI (Recommended)**
```bash
python main.py ui
# Open http://localhost:8501
```

**Option B: API Server**
```bash
python main.py api
# Open http://localhost:8000/docs
```

**Option C: Docker**
```bash
docker-compose up
# API: http://localhost:8000
# UI: http://localhost:8501
```

---

## 🔄 How It Works

### Multi-Agent Pipeline

Each agent builds on previous agent's output:

```
1. PM Agent: Analyze requirements
     ↓
2. Architect Agent: Design system
     ↓
3. Coder Agent: Generate code
     ↓
4. Reviewer Agent: Check quality
     ├─ If rejected → back to Coder
     ↓
5. Tester Agent: Create tests
     ├─ If tests fail → back to Coder
     ↓
6. Critic Agent: Final review
     ├─ If rejected → rollback to problematic agent
     ↓
✅ Complete working solution
```

### Agent Communication

All agents share a **Pydantic state object** that flows through the pipeline:

```python
state = {
    user_prompt: "Build a todo list",
    requirements_doc: "PRD from PM...",          # Updated by PM
    technical_design: "Architecture...",         # Updated by Architect
    generated_code: {"main.py": "code..."},      # Updated by Coder
    review_approved: True,                       # Updated by Reviewer
    tests_passed: True,                          # Updated by Tester
    critic_approved: True                        # Updated by Critic
}
```

### Conditional Routing

Agents can send work back to previous agents:
- **Reviewer rejects code** → Coder regenerates
- **Tests fail** → Coder improves code
- **Critic finds issues** → Rollback to relevant agent

---

## 🔐 Security

✅ **API Keys**: Stored in .env (Git-ignored)  
✅ **Input Validation**: Pydantic type checking  
✅ **Code Execution**: E2B Sandbox isolation  
✅ **CORS**: Only localhost:8501  
✅ **Session Isolation**: UUID-based per-user isolation  
✅ **No Secrets in Logs**: Generic error messages  

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| Total Pipeline Time | 60-120 seconds |
| PM Agent | 15-20s |
| Architect Agent | 15-20s |
| Coder Agent | 20-30s |
| Reviewer Agent | 10-15s |
| Tester Agent | 10-15s |
| Critic Agent | 10-15s |
| Total Tokens | ~10,000 |
| Cost per Run | ~$0.10 |

---

## 🎓 Understanding the Architecture

For detailed technical documentation on:
- **What each agent does**
- **Loops, retries, and branching**
- **Conditional edges and state management**
- **Pydantic type safety**
- **Docker containerization**
- **E2B code sandboxing**
- **Security implementation**
- **Challenges and solutions**

See: `COMPREHENSIVE_PROJECT_DOCUMENTATION.md`

---

## 📝 Example Use Cases

1. **Rapid Prototyping** - Build MVPs in minutes
2. **Learning Tool** - See how AI designs and codes apps
3. **Code Generation** - Auto-generate boilerplate
4. **Architecture Review** - Get AI perspective on design
5. **Test Generation** - Create comprehensive tests automatically

---

## 🤝 Contributing

Contributions welcome! Areas to improve:
- Support more LLMs (Claude, GPT-4)
- Human-in-the-loop checkpoints
- Additional code validators
- Performance optimizations
- Better error messages

---

## 📄 License

MIT License - See LICENSE file

---

## 🙋 Support

Questions? Check:
1. `COMPREHENSIVE_PROJECT_DOCUMENTATION.md` - Technical deep-dive
2. `README.md` - Quick start guide
3. GitHub Issues - For bugs

---

**Built with ❤️ using LangGraph + Google Gemini AI**

*Created: April 7, 2026*
