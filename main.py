"""
Main entry point for Autonomous Dev Agent
Supports CLI, API server, and Streamlit UI
"""

import argparse
import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def run_api():
    """Start FastAPI server"""
    import uvicorn
    from api.routes import app
    
    print("[*] Starting FastAPI server...")
    print("[*] API will be available at: http://localhost:8000")
    print("[*] Interactive docs: http://localhost:8000/docs")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)


def run_ui():
    """Start Streamlit UI"""
    import os
    
    print("[*] Starting Streamlit UI...")
    print("[*] UI will be available at: http://localhost:8501")
    
    # Run streamlit
    os.system("streamlit run ui/app.py")


def run_pipeline(prompt: str, user_id: str = None):
    """Run pipeline from command line"""
    from graph.state import AgentState
    from graph.builder import get_graph
    from tools import get_generator
    import json
    
    print("[*] Starting autonomous development pipeline...")
    print(f"[*] Prompt: {prompt}\n")
    
    # Create initial state
    state = AgentState(
        user_prompt=prompt,
        user_id=user_id or "cli_user"
    )
    
    # Get graph
    graph = get_graph()
    
    # Execute pipeline
    try:
        result = graph.invoke(state.dict())
        
        # Print results
        print("\n" + "="*60)
        print("PIPELINE EXECUTION COMPLETE")
        print("="*60)
        
        final_state = AgentState(**result)
        
        print(f"\n✅ Status: {'COMPLETE' if final_state.pipeline_complete else 'IN PROGRESS'}")
        print(f"📋 Steps Completed: {final_state.current_step}/6")
        print(f"🔤 Total Tokens Used: {final_state.total_tokens_used}")
        print(f"⏱️ Total Execution Time: {final_state.total_execution_time:.2f}s")
        
        if final_state.generated_code:
            print(f"\n📁 Generated Files ({len(final_state.generated_code)}):")
            for filename in final_state.generated_files_list or []:
                print(f"  - {filename}")
        
        if final_state.review_approved:
            print("\n✅ Code Review: APPROVED")
        else:
            print("\n❌ Code Review: NEEDS REVISION")
        
        if final_state.tests_passed:
            print("✅ Tests: ALL PASSED")
        else:
            print("❌ Tests: FAILED")
        
        if final_state.critic_approved:
            print("✅ Critic Review: APPROVED")
        else:
            print("❌ Critic Review: NEEDS REVISION")
        
        print("\nExecution History:")
        for entry in final_state.execution_history:
            print(f"  {entry['agent']:20} - {entry['status']:10} ({entry['duration']:.2f}s, {entry['tokens']} tokens)")
        
    except Exception as e:
        print(f"\n❌ Pipeline failed: {str(e)}")
        import traceback
        traceback.print_exc()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Autonomous Dev Agent - AI-powered code generation system"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # API command
    api_parser = subparsers.add_parser("api", help="Start FastAPI server")
    
    # UI command
    ui_parser = subparsers.add_parser("ui", help="Start Streamlit UI")
    
    # Pipeline command
    pipeline_parser = subparsers.add_parser("pipeline", help="Run pipeline from CLI")
    pipeline_parser.add_argument("prompt", help="User request/prompt")
    pipeline_parser.add_argument("--user-id", help="User ID (optional)")
    
    args = parser.parse_args()
    
    if args.command == "api":
        run_api()
    elif args.command == "ui":
        run_ui()
    elif args.command == "pipeline":
        run_pipeline(args.prompt, args.user_id)
    else:
        print("🤖 Autonomous Dev Agent")
        print("\nAvailable commands:")
        print("  python main.py api              - Start FastAPI server")
        print("  python main.py ui               - Start Streamlit UI")
        print("  python main.py pipeline <prompt> - Run pipeline from CLI")
        print("\nExample:")
        print('  python main.py pipeline "Build a simple REST API"')
        parser.print_help()


if __name__ == "__main__":
    main()
