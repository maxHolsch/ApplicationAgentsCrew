"""
Conversation Logger for Application Filler-Outer

Logs all conversation interactions, agent responses, and final results to structured log files.
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path


class ConversationLogger:
    """Handles logging of all conversation interactions and agent responses"""

    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        # Create session-specific log file
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_log_file = self.log_dir / f"conversation_{self.session_id}.json"

        # Initialize conversation data structure
        self.conversation_data = {
            "session_id": self.session_id,
            "start_time": datetime.now().isoformat(),
            "interactions": [],
            "agent_responses": [],
            "evaluations": [],
            "final_results": None,
            "metadata": {
                "total_interactions": 0,
                "application_versions_created": 0,
                "evaluations_completed": 0
            }
        }

        # Setup file logging
        self._setup_file_logging()

        # Log session start
        self.log_session_start()

    def _setup_file_logging(self):
        """Setup file-based logging for detailed logs"""
        log_file = self.log_dir / f"detailed_{self.session_id}.log"

        # Create logger
        self.logger = logging.getLogger(f"conversation_{self.session_id}")
        self.logger.setLevel(logging.INFO)

        # Create file handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)

        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)

        # Add handler to logger
        self.logger.addHandler(file_handler)

    def log_session_start(self):
        """Log the start of a new conversation session"""
        self.logger.info(f"Starting new conversation session: {self.session_id}")
        self._save_conversation_data()

    def log_user_input(self, prompt: str, context: str = ""):
        """Log user input/prompt"""
        interaction = {
            "timestamp": datetime.now().isoformat(),
            "type": "user_input",
            "prompt": prompt,
            "context": context
        }

        self.conversation_data["interactions"].append(interaction)
        self.conversation_data["metadata"]["total_interactions"] += 1

        self.logger.info(f"User Input: {prompt[:100]}..." if len(prompt) > 100 else f"User Input: {prompt}")
        self._save_conversation_data()

    def log_agent_response(self, agent_name: str, agent_type: str, response: str, task_description: str = ""):
        """Log individual agent responses"""
        agent_response = {
            "timestamp": datetime.now().isoformat(),
            "agent_name": agent_name,
            "agent_type": agent_type,
            "task_description": task_description,
            "response": response,
            "response_length": len(response)
        }

        self.conversation_data["agent_responses"].append(agent_response)

        if agent_type == "application":
            self.conversation_data["metadata"]["application_versions_created"] += 1

        self.logger.info(f"Agent Response - {agent_name} ({agent_type}): {len(response)} characters")
        self._save_conversation_data()

    def log_evaluation(self, evaluator_name: str, evaluation: str, scores: Dict[str, Any] = None):
        """Log evaluation results from YC partner agents"""
        evaluation_data = {
            "timestamp": datetime.now().isoformat(),
            "evaluator_name": evaluator_name,
            "evaluation": evaluation,
            "scores": scores or {},
            "evaluation_length": len(evaluation)
        }

        self.conversation_data["evaluations"].append(evaluation_data)
        self.conversation_data["metadata"]["evaluations_completed"] += 1

        self.logger.info(f"Evaluation - {evaluator_name}: {len(evaluation)} characters")
        self._save_conversation_data()

    def log_final_results(self, results: Dict[str, Any]):
        """Log the final results of the application creation process"""
        self.conversation_data["final_results"] = {
            "timestamp": datetime.now().isoformat(),
            "results": results,
            "application_count": len(results.get("application_versions", [])),
            "evaluation_count": len(results.get("evaluations", [])),
            "has_recommendation": "recommendation" in results
        }

        self.logger.info(f"Final Results: {len(results.get('application_versions', []))} applications, {len(results.get('evaluations', []))} evaluations")
        self._save_conversation_data()

    def log_error(self, error_type: str, error_message: str, context: Dict[str, Any] = None):
        """Log errors that occur during the process"""
        error_data = {
            "timestamp": datetime.now().isoformat(),
            "error_type": error_type,
            "error_message": error_message,
            "context": context or {}
        }

        self.conversation_data["interactions"].append({
            "timestamp": datetime.now().isoformat(),
            "type": "error",
            "error_data": error_data
        })

        self.logger.error(f"Error - {error_type}: {error_message}")
        self._save_conversation_data()

    def _save_conversation_data(self):
        """Save current conversation data to JSON file"""
        try:
            with open(self.session_log_file, 'w', encoding='utf-8') as f:
                json.dump(self.conversation_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Failed to save conversation data: {str(e)}")

    def get_session_summary(self) -> Dict[str, Any]:
        """Get a summary of the current session"""
        return {
            "session_id": self.session_id,
            "duration": self._calculate_session_duration(),
            "metadata": self.conversation_data["metadata"],
            "log_files": {
                "conversation_log": str(self.session_log_file),
                "detailed_log": str(self.log_dir / f"detailed_{self.session_id}.log")
            }
        }

    def _calculate_session_duration(self) -> str:
        """Calculate session duration"""
        start_time = datetime.fromisoformat(self.conversation_data["start_time"])
        duration = datetime.now() - start_time
        return str(duration).split('.')[0]  # Remove microseconds

    def display_full_conversation_summary(self):
        """Display a comprehensive summary of the entire conversation"""
        print("\n" + "="*100)
        print("📋 COMPLETE CONVERSATION LOG SUMMARY")
        print("="*100)

        # Session info
        print(f"🆔 Session ID: {self.session_id}")
        print(f"⏱️  Duration: {self._calculate_session_duration()}")
        print(f"📅 Started: {self.conversation_data['start_time']}")

        # Metadata
        metadata = self.conversation_data["metadata"]
        print(f"\n📊 Session Statistics:")
        print(f"   • Total Interactions: {metadata['total_interactions']}")
        print(f"   • Application Versions Created: {metadata['application_versions_created']}")
        print(f"   • Evaluations Completed: {metadata['evaluations_completed']}")

        # User inputs
        print(f"\n🎯 User Prompts:")
        for i, interaction in enumerate([i for i in self.conversation_data['interactions'] if i['type'] == 'user_input'], 1):
            print(f"   {i}. {interaction['prompt']}")
            if interaction.get('context'):
                print(f"      Context: {interaction['context']}")

        # Agent responses summary
        print(f"\n🤖 Agent Responses Summary:")
        for response in self.conversation_data['agent_responses']:
            print(f"   • {response['agent_name']} ({response['agent_type']}): {response['response_length']} chars")

        # Evaluations summary
        print(f"\n🔍 Evaluations Summary:")
        for eval_data in self.conversation_data['evaluations']:
            print(f"   • {eval_data['evaluator_name']}: {eval_data['evaluation_length']} chars")

        # Final results
        if self.conversation_data['final_results']:
            final = self.conversation_data['final_results']
            print(f"\n✅ Final Results:")
            print(f"   • Applications Generated: {final['application_count']}")
            print(f"   • Evaluations Completed: {final['evaluation_count']}")
            print(f"   • Has Recommendation: {final['has_recommendation']}")

        # Log files
        print(f"\n📁 Log Files Created:")
        print(f"   • Conversation Log: {self.session_log_file}")
        print(f"   • Detailed Log: {self.log_dir / f'detailed_{self.session_id}.log'}")

        print("="*100)

    def display_full_answers(self):
        """Display all complete agent responses and evaluations"""
        print("\n" + "="*100)
        print("📖 COMPLETE AGENT RESPONSES AND EVALUATIONS")
        print("="*100)

        # Display all application responses
        print("\n📝 APPLICATION RESPONSES:")
        print("-" * 50)
        for i, response in enumerate(self.conversation_data['agent_responses'], 1):
            if response['agent_type'] == 'application':
                print(f"\n{i}. {response['agent_name'].upper()} AGENT RESPONSE:")
                print(f"Task: {response.get('task_description', 'N/A')}")
                print(f"Response Length: {response['response_length']} characters")
                print(f"Timestamp: {response['timestamp']}")
                print("-" * 40)
                print(response['response'])
                print("-" * 40)

        # Display all evaluations
        print("\n🔍 EVALUATION RESPONSES:")
        print("-" * 50)
        for i, evaluation in enumerate(self.conversation_data['evaluations'], 1):
            print(f"\n{i}. {evaluation['evaluator_name'].upper()} EVALUATION:")
            print(f"Evaluation Length: {evaluation['evaluation_length']} characters")
            print(f"Timestamp: {evaluation['timestamp']}")
            if evaluation.get('scores'):
                print(f"Scores: {evaluation['scores']}")
            print("-" * 40)
            print(evaluation['evaluation'])
            print("-" * 40)

        # Display final recommendation if available
        if self.conversation_data['final_results'] and self.conversation_data['final_results']['results'].get('recommendation'):
            print("\n💡 FINAL RECOMMENDATION:")
            print("-" * 50)
            print(self.conversation_data['final_results']['results']['recommendation'])

        print("\n" + "="*100)

    def end_session(self):
        """End the conversation session and finalize logs"""
        self.conversation_data["end_time"] = datetime.now().isoformat()
        self.logger.info(f"Ending conversation session: {self.session_id}")
        self._save_conversation_data()

        # Display complete summary
        self.display_full_conversation_summary()
        self.display_full_answers()


class ConversationLoggerSingleton:
    """Singleton wrapper for ConversationLogger to ensure single instance per session"""
    _instance = None

    @classmethod
    def get_instance(cls, log_dir: str = "logs") -> ConversationLogger:
        if cls._instance is None:
            cls._instance = ConversationLogger(log_dir)
        return cls._instance

    @classmethod
    def reset_instance(cls):
        if cls._instance:
            cls._instance.end_session()
        cls._instance = None


# Convenience functions for easy integration
def get_conversation_logger(log_dir: str = "logs") -> ConversationLogger:
    """Get the conversation logger instance"""
    return ConversationLoggerSingleton.get_instance(log_dir)

def log_user_input(prompt: str, context: str = ""):
    """Convenience function to log user input"""
    logger = get_conversation_logger()
    logger.log_user_input(prompt, context)

def log_agent_response(agent_name: str, agent_type: str, response: str, task_description: str = ""):
    """Convenience function to log agent response"""
    logger = get_conversation_logger()
    logger.log_agent_response(agent_name, agent_type, response, task_description)

def log_evaluation(evaluator_name: str, evaluation: str, scores: Dict[str, Any] = None):
    """Convenience function to log evaluation"""
    logger = get_conversation_logger()
    logger.log_evaluation(evaluator_name, evaluation, scores)

def log_final_results(results: Dict[str, Any]):
    """Convenience function to log final results"""
    logger = get_conversation_logger()
    logger.log_final_results(results)

def end_conversation():
    """Convenience function to end conversation and display full summary"""
    ConversationLoggerSingleton.reset_instance()