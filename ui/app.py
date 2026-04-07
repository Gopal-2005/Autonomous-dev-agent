"""
Streamlit UI - Frontend for Autonomous Dev Agent
Real-time visualization of pipeline execution and interaction points
"""

import streamlit as st
import requests
import time
import json
from datetime import datetime
from typing import Optional

# Configure page
st.set_page_config(
    page_title="Autonomous Dev Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .agent-badge {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 5px;
        margin: 5px 0;
        font-weight: bold;
    }
    .agent-pm { background-color: #E8F4F8; color: #1F77B4; }
    .agent-architect { background-color: #FFF4E6; color: #FF7F0E; }
    .agent-coder { background-color: #F0F7E8; color: #2CA02C; }
    .agent-reviewer { background-color: #FCF0F5; color: #D62728; }
    .agent-tester { background-color: #F8E8FF; color: #9467BD; }
    .agent-critic { background-color: #FFE8E8; color: #E377C2; }
    .status-complete { color: #2CA02C; font-weight: bold; }
    .status-in-progress { color: #FF7F0E; font-weight: bold; }
    .status-pending { color: #808080; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "api_running" not in st.session_state:
    st.session_state.api_running = True

# Sidebar
with st.sidebar:
    st.title("🤖 Autonomous Dev Agent")
    st.markdown("---")
    
    st.markdown("### About")
    st.info("""
    This is an autonomous code generation system that uses multiple AI agents to:
    - 📋 Generate requirements
    - 🏗️ Design architecture
    - 💻 Write code
    - 👀 Review code
    - 🧪 Generate tests
    - ✅ Final quality check
    """)
    
    st.markdown("---")
    
    st.markdown("### Configuration")
    api_url = st.text_input(
        "API URL",
        value="http://localhost:8000",
        key="api_url"
    )
    
    st.markdown("---")
    st.markdown("### How it works")
    st.markdown("""
    1. **Enter requirements** - Describe what you want to build
    2. **Review architecture** - AI designs the system
    3. **Generate code** - AI writes production code
    4. **Review & test** - Automated quality checks
    5. **Final approval** - You approve or request changes
    6. **Download** - Get your complete codebase
    """)


# Main content
st.header("🚀 Code Generation Pipeline")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["New Request", "Pipeline Status", "Generated Code", "Documentation"])

with tab1:
    st.subheader("Submit a New Code Generation Request")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        user_prompt = st.text_area(
            "Describe what you want to build:",
            height=200,
            placeholder="""Example: Build a task management API with:
- User authentication (JWT)
- Create, read, update, delete tasks
- Task categories and priority levels
- Due dates and reminders
- PostgreSQL database
- FastAPI framework"""
        )
    
    with col2:
        st.write("### Example Topics")
        examples = [
            "🛍️ E-commerce API",
            "📱 Social Media App",
            "💬 Chat Application",
            "📊 Analytics Dashboard",
            "🎮 Game Backend"
        ]
        for example in examples:
            if st.button(example, key=example):
                st.session_state.example_selected = example
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        user_id = st.text_input("User ID (optional)", value="user_123")
    
    with col2:
        st.write("")  # Spacing
    
    with col3:
        st.write("")  # Spacing
    
    if st.button("🚀 Start Pipeline", key="start_pipeline", use_container_width=True):
        if not user_prompt.strip():
            st.error("Please enter a description")
        else:
            with st.spinner("Starting pipeline..."):
                try:
                    response = requests.post(
                        f"{api_url}/pipeline/start",
                        json={
                            "prompt": user_prompt,
                            "user_id": user_id or None
                        },
                        timeout=300  # 5 minutes for full pipeline execution
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.session_id = data["session_id"]
                        st.success(f"✅ Pipeline started! Session ID: {data['session_id']}")
                        st.info(f"Current agent: {data['current_agent']}")
                    else:
                        st.error(f"❌ Error: {response.text}")
                
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to API. Is the server running?")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")


with tab2:
    st.subheader("Pipeline Execution Status")
    
    if st.session_state.session_id:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write(f"**Session ID:** `{st.session_state.session_id}`")
        
        with col2:
            if st.button("🔄 Refresh Status"):
                st.rerun()
        
        st.info("💡 Tip: Click Refresh button to see live progress!")
        
        if st.button("🔄 Refresh Status", key="refresh_status"):
            pass
        
        try:
            response = requests.get(
                f"{api_url}/pipeline/{st.session_state.session_id}/status",
                timeout=300
            )
            
            if response.status_code == 200:
                status = response.json()
                
                # Show live agent execution
                st.subheader("📊 Agent Execution Progress")
                if status.get("execution_history"):
                    for entry in status["execution_history"]:
                        agent_name = entry.get("agent", "Unknown").replace("_agent", "").title()
                        duration = entry.get("duration", 0)
                        tokens = entry.get("tokens", 0)
                        st.success(f"✅ **{agent_name}**: {duration:.2f}s | Tokens: {tokens}")
                
                # Current status
                st.divider()
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Current Step", status["current_step"], "/6")
                
                with col2:
                    st.metric("Status", status["status"].upper())
                
                with col3:
                    st.metric("Total Tokens", status.get("total_tokens_used", "N/A"))
                
                with col4:
                    progress = (status["current_step"] / 6) * 100
                    st.metric("Progress", f"{int(progress)}%", "6")
                
                # If complete, show final info
                if status.get("status") == "complete":
                    st.success("🎉 Pipeline execution complete!")
                    st.balloons()
                else:
                    st.warning("⏳ Pipeline still running... Keep refreshing to see updates!")
        
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to API. Is the server running?")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
    
    else:
        st.info("Start a new pipeline to see status updates")


with tab3:
    st.subheader("Generated Code Files")
    
    if st.session_state.session_id:
        try:
            response = requests.get(
                f"{api_url}/pipeline/{st.session_state.session_id}/output",
                timeout=10
            )
            
            if response.status_code == 200:
                output = response.json()
                
                st.metric("Total Files", output["total_files"])
                
                # File list
                if output["files"]:
                    st.markdown("### Files Generated")
                    
                    selected_file = st.selectbox(
                        "Select file to view:",
                        list(output["files"].keys())
                    )
                    
                    if selected_file:
                        # Get full code
                        code_response = requests.get(
                            f"{api_url}/pipeline/{st.session_state.session_id}/code/{selected_file}",
                            timeout=10
                        )
                        
                        if code_response.status_code == 200:
                            code_obj = code_response.json()
                            
                            st.markdown(f"**File:** `{selected_file}`")
                            st.markdown(f"**Language:** `{code_obj['language']}`")
                            
                            st.code(code_obj["code"], language=code_obj["language"])
                            
                            st.download_button(
                                label="📥 Download File",
                                data=code_obj["code"],
                                file_name=selected_file,
                                mime="text/plain"
                            )
                
            else:
                st.info("Code generation not yet complete")
        
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to API")
        except Exception as e:
            st.error(f"Error: {str(e)}")
    
    else:
        st.info("Start a new pipeline to see generated code")


with tab4:
    st.subheader("Documentation & Help")
    
    st.markdown("""
    ### Pipeline Stages
    
    #### 1️⃣ PM Agent - Requirements
    - Reads your user request
    - Generates comprehensive PRD
    - Identifies features and constraints
    
    #### 2️⃣ Architect Agent - Design
    - Creates technical design
    - Proposes technology stack
    - Designs API endpoints
    - **⏸️ Awaits your approval**
    
    #### 3️⃣ Coder Agent - Implementation
    - Generates production code
    - Implements all features
    - Follows best practices
    
    #### 4️⃣ Reviewer Agent - Code Review
    - Reviews code quality
    - Checks for issues
    - Validates best practices
    
    #### 5️⃣ Tester Agent - Testing
    - Generates test files
    - Executes tests
    - Validates functionality
    
    #### 6️⃣ Critic Agent - Final Review
    - Meta-review of entire pipeline
    - Risk assessment
    - Final approval or rollback
    
    ### API Endpoints
    
    - `POST /pipeline/start` - Start a new pipeline
    - `GET /pipeline/{id}/status` - Get pipeline status
    - `GET /pipeline/{id}/output` - Get generated code
    - `POST /pipeline/{id}/approve` - Approve architecture
    
    ### Tips
    
    - Be specific in your requirements
    - Include technology preferences if you have them
    - Review the architecture before proceeding
    - Check generated code quality
    """)


# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>Autonomous Dev Agent | Built with LangGraph & Google Gemini</p>
    <p><small>© 2026 | Open Source</small></p>
</div>
""", unsafe_allow_html=True)
