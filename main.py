#!/usr/bin/env python3
"""
Application Filler-Outer with CrewAI

A sophisticated application writing assistant that uses RAG search on past applications
and employs 5 specialized agents to create different versions, then 2 YC partner agents
to evaluate and select the best version.
"""

import os
import sys
import json
import argparse
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from datetime import datetime

# Import our modules
from rag_system import RAGSystem
from workflows.application_crew import ApplicationCrewOrchestrator
from conversation_logger import get_conversation_logger, log_user_input, log_final_results, end_conversation


class ApplicationFillerOuter:
    """Main application class for the Application Filler-Outer system"""

    def __init__(self, openai_api_key: str):
        self.openai_api_key = openai_api_key
        self.rag_system = None
        self.orchestrator = None
        self.initialized = False

    def initialize(self, force_reindex: bool = False) -> bool:
        """Initialize the RAG system and orchestrator"""
        try:
            print("🔧 Initializing Application Filler-Outer...")

            # Initialize RAG system
            print("📚 Setting up RAG system...")
            self.rag_system = RAGSystem(self.openai_api_key)

            # Index documents
            print("📖 Indexing application documents...")
            success = self.rag_system.index_documents(force_reindex=force_reindex)
            if not success:
                print("❌ Failed to index documents")
                return False

            # Get stats
            stats = self.rag_system.get_stats()
            print(f"✅ Indexed {stats.get('total_chunks', 0)} chunks from {stats.get('unique_documents', 0)} documents")

            # Initialize orchestrator
            print("🤖 Setting up AI agents...")
            self.orchestrator = ApplicationCrewOrchestrator(self.rag_system)
            print(f"✅ Created {len(self.orchestrator.application_agents)} application agents and {len(self.orchestrator.evaluator_agents)} evaluator agents")

            self.initialized = True
            print("🚀 Application Filler-Outer ready!")
            return True

        except Exception as e:
            print(f"❌ Initialization failed: {str(e)}")
            return False

    def create_application(self, prompt: str, context: str = "", save_results: bool = True) -> Dict[str, Any]:
        """Create and evaluate application versions"""
        if not self.initialized:
            print("❌ System not initialized. Call initialize() first.")
            return {"error": "System not initialized"}

        try:
            # Log user input
            log_user_input(prompt, context)

            # Run the full process
            results = self.orchestrator.run_full_process(prompt, context)

            # Log final results
            log_final_results(results)

            # Save results if requested
            if save_results and "error" not in results:
                self._save_results(results)

            return results

        except Exception as e:
            error_result = {
                "error": f"Application creation failed: {str(e)}",
                "prompt": prompt,
                "context": context,
                "timestamp": datetime.now().isoformat()
            }
            print(f"❌ Application creation failed: {str(e)}")

            # Log the error
            logger = get_conversation_logger()
            logger.log_error("application_creation", str(e), {"prompt": prompt, "context": context})

            return error_result

    def _save_results(self, results: Dict[str, Any]) -> str:
        """Save results to a JSON file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"application_results_{timestamp}.json"

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)

            print(f"💾 Results saved to: {filename}")
            return filename

        except Exception as e:
            print(f"⚠️ Failed to save results: {str(e)}")
            return ""

    def search_applications(self, query: str, max_results: int = 10) -> Dict[str, Any]:
        """Search through past applications"""
        if not self.rag_system:
            return {"error": "RAG system not initialized"}

        try:
            results = self.rag_system.search(query, n_results=max_results)
            return {
                "query": query,
                "results": results,
                "count": len(results)
            }
        except Exception as e:
            return {"error": f"Search failed: {str(e)}"}

    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        if not self.rag_system:
            return {"error": "System not initialized"}

        stats = self.rag_system.get_stats()
        stats["agents_available"] = len(self.orchestrator.application_agents) if self.orchestrator else 0
        stats["evaluators_available"] = len(self.orchestrator.evaluator_agents) if self.orchestrator else 0
        return stats

    def display_results_summary(self, results: Dict[str, Any]):
        """Display a formatted summary of results"""
        if "error" in results:
            print(f"❌ Error: {results['error']}")
            return

        print("\n" + "="*80)
        print("📋 APPLICATION CREATION RESULTS SUMMARY")
        print("="*80)

        # Show prompt
        print(f"🎯 Prompt: {results.get('application_prompt', 'N/A')}")

        # Show application versions
        applications = results.get('application_versions', [])
        print(f"\n📝 Generated {len(applications)} Application Versions:")
        for i, app in enumerate(applications, 1):
            print(f"\n{i}. Application Version {i} (Preview):")
            preview = app[:200] + "..." if len(app) > 200 else app
            print(f"   {preview}")

        # Show evaluation summary
        print(f"\n🔍 Evaluation Summary:")
        print(f"   Market Expert Evaluation: Available")
        print(f"   Execution Expert Evaluation: Available")

        # Show recommendation
        print(f"\n💡 Recommendation: {results.get('recommendation', 'See detailed evaluation reports')}")

        print("\n" + "="*80)

        # Display complete conversation log and full answers
        logger = get_conversation_logger()
        logger.display_full_conversation_summary()
        logger.display_full_answers()

    def end_conversation(self):
        """End the conversation and display full logs"""
        end_conversation()


def main():
    """Main CLI interface"""
    parser = argparse.ArgumentParser(description="Application Filler-Outer with CrewAI")
    parser.add_argument("--init", action="store_true", help="Initialize the system")
    parser.add_argument("--reindex", action="store_true", help="Force reindex of documents")
    parser.add_argument("--prompt", type=str, help="Application prompt to respond to")
    parser.add_argument("--context", type=str, default="", help="Additional context for the application")
    parser.add_argument("--search", type=str, help="Search through past applications")
    parser.add_argument("--stats", action="store_true", help="Show system statistics")
    parser.add_argument("--interactive", action="store_true", help="Run in interactive mode")

    args = parser.parse_args()

    # Load environment variables
    load_dotenv()

    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not found in environment variables.")
        print("Please create a .env file with your OpenAI API key (see .env.example)")
        sys.exit(1)

    # Initialize system
    app = ApplicationFillerOuter(api_key)

    # Handle commands
    if args.init or args.reindex:
        success = app.initialize(force_reindex=args.reindex)
        if not success:
            sys.exit(1)
        print("✅ System initialized successfully!")

    elif args.search:
        if not app.initialize():
            sys.exit(1)
        results = app.search_applications(args.search)
        print(f"\n🔍 Search Results for: '{args.search}'")
        print(f"Found {results.get('count', 0)} results")
        for i, result in enumerate(results.get('results', [])[:5], 1):
            print(f"\n{i}. {result['metadata']['filename']} (Score: {result['relevance_score']:.3f})")
            print(f"   {result['content'][:200]}...")

    elif args.stats:
        if not app.initialize():
            sys.exit(1)
        stats = app.get_system_stats()
        print("\n📊 System Statistics:")
        for key, value in stats.items():
            print(f"   {key}: {value}")

    elif args.prompt:
        if not app.initialize():
            sys.exit(1)
        print(f"\n🎯 Creating application for prompt: {args.prompt}")
        results = app.create_application(args.prompt, args.context)
        app.display_results_summary(results)
        app.end_conversation()

    elif args.interactive:
        if not app.initialize():
            sys.exit(1)
        interactive_mode(app)

    else:
        print("Application Filler-Outer - CrewAI-powered application writing assistant")
        print("\nUsage examples:")
        print("  python main.py --init                    # Initialize the system")
        print("  python main.py --prompt 'Your prompt'    # Create an application")
        print("  python main.py --search 'innovation'     # Search past applications")
        print("  python main.py --stats                   # Show system statistics")
        print("  python main.py --interactive             # Interactive mode")
        print("\nFor more options: python main.py --help")


def interactive_mode(app: ApplicationFillerOuter):
    """Run the application in interactive mode"""
    print("\n🎯 Welcome to Interactive Application Mode!")
    print("Type 'help' for commands or 'quit' to exit.")

    while True:
        try:
            command = input("\n> ").strip()

            if command.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break

            elif command.lower() == 'help':
                print("\nAvailable commands:")
                print("  create <prompt>     - Create an application for the given prompt")
                print("  search <query>      - Search through past applications")
                print("  stats              - Show system statistics")
                print("  logs               - Display full conversation logs")
                print("  quit               - Exit interactive mode")

            elif command.lower() == 'stats':
                stats = app.get_system_stats()
                print("\n📊 System Statistics:")
                for key, value in stats.items():
                    print(f"   {key}: {value}")

            elif command.lower() == 'logs':
                logger = get_conversation_logger()
                logger.display_full_conversation_summary()
                logger.display_full_answers()

            elif command.lower().startswith('search '):
                query = command[7:].strip()
                if query:
                    results = app.search_applications(query)
                    print(f"\n🔍 Search Results for: '{query}'")
                    print(f"Found {results.get('count', 0)} results")
                    for i, result in enumerate(results.get('results', [])[:3], 1):
                        print(f"\n{i}. {result['metadata']['filename']} (Score: {result['relevance_score']:.3f})")
                        print(f"   {result['content'][:150]}...")
                else:
                    print("❌ Please provide a search query")

            elif command.lower().startswith('create '):
                prompt = command[7:].strip()
                if prompt:
                    print(f"\n🎯 Creating application for: {prompt}")
                    context = input("Additional context (optional): ").strip()
                    results = app.create_application(prompt, context)
                    app.display_results_summary(results)
                else:
                    print("❌ Please provide an application prompt")

            else:
                print("❌ Unknown command. Type 'help' for available commands.")

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")

    # End conversation when exiting interactive mode
    app.end_conversation()


if __name__ == "__main__":
    main()