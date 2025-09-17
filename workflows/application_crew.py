from crewai import Crew, Task, Process
from typing import Dict, List, Any
import json
from datetime import datetime
from agents.application_agents import create_application_agents, get_agent_instructions
from agents.evaluator_agents import create_evaluator_agents, get_evaluation_criteria
from conversation_logger import log_agent_response, log_evaluation


class ApplicationCrewOrchestrator:
    """Orchestrates the entire application creation and evaluation process"""

    def __init__(self, rag_system):
        self.rag_system = rag_system
        self.application_agents = create_application_agents(rag_system)
        self.evaluator_agents = create_evaluator_agents(rag_system)
        self.agent_instructions = get_agent_instructions()
        self.evaluation_criteria = get_evaluation_criteria()

    def create_application_tasks(self, application_prompt: str, context: str = "") -> List[Task]:
        """Create tasks for each application agent"""
        tasks = []

        base_instructions = f"""
        APPLICATION PROMPT: {application_prompt}

        ADDITIONAL CONTEXT: {context}

        Your task is to create a compelling application response that showcases the candidate's strengths
        from your unique perspective. Use the RAG tools to search for relevant examples, experiences,
        and content from past applications that align with your focus area.

        IMPORTANT GUIDELINES:
        1. Use rag_search to find relevant content from past applications
        2. Use get_application_context to understand how similar topics were handled before
        3. Create an original response that builds on past experiences but is tailored to this specific prompt
        4. Maintain authenticity while highlighting your focus area's strengths
        5. Aim for 300-500 words unless the prompt specifies otherwise
        6. Be specific and provide concrete examples where possible
        """

        # Technical Agent Task
        technical_task = Task(
            description=f"""{base_instructions}

            FOCUS: Technical Excellence
            Your approach should emphasize:
            - Technical depth and engineering excellence
            - Complex problem-solving capabilities
            - System architecture and scalability thinking
            - Innovation in technical solutions
            - Evidence of technical leadership

            Search for technical projects, engineering challenges, and innovative solutions from past applications.
            Create a response that demonstrates exceptional technical capability and engineering mindset.
            """,
            agent=self.application_agents["technical"],
            expected_output="A technically-focused application response of 300-500 words highlighting engineering excellence and innovation"
        )

        # Leadership Agent Task
        leadership_task = Task(
            description=f"""{base_instructions}

            FOCUS: Leadership & Impact
            Your approach should emphasize:
            - Leadership experience and team management
            - Strategic thinking and business impact
            - Ability to drive organizational change
            - Stakeholder management and influence
            - Measurable business outcomes

            Search for leadership roles, team management experiences, and business impact examples from past applications.
            Create a response that demonstrates strong leadership capability and proven business impact.
            """,
            agent=self.application_agents["leadership"],
            expected_output="A leadership-focused application response of 300-500 words highlighting management experience and business impact"
        )

        # Innovation Agent Task
        innovation_task = Task(
            description=f"""{base_instructions}

            FOCUS: Innovation & Creativity
            Your approach should emphasize:
            - Creative problem-solving and breakthrough thinking
            - Unconventional approaches and novel solutions
            - Challenging status quo and pioneering work
            - Future-oriented and visionary thinking
            - Experimental and exploratory mindset

            Search for creative projects, innovative approaches, and breakthrough solutions from past applications.
            Create a response that demonstrates exceptional creativity and innovative thinking.
            """,
            agent=self.application_agents["innovation"],
            expected_output="An innovation-focused application response of 300-500 words highlighting creative problem-solving and breakthrough thinking"
        )

        # Results Agent Task
        results_task = Task(
            description=f"""{base_instructions}

            FOCUS: Results & Achievement
            Your approach should emphasize:
            - Quantifiable achievements and proven track record
            - Specific metrics and measurable outcomes
            - Consistent delivery and performance excellence
            - Awards, recognition, and accolades
            - Process improvements and efficiency gains

            Search for achievements, metrics, awards, and performance outcomes from past applications.
            Create a response that demonstrates exceptional results delivery and proven performance.
            """,
            agent=self.application_agents["results"],
            expected_output="A results-focused application response of 300-500 words highlighting quantifiable achievements and proven track record"
        )

        # Storytelling Agent Task
        storytelling_task = Task(
            description=f"""{base_instructions}

            FOCUS: Storytelling & Vision
            Your approach should emphasize:
            - Compelling personal narrative and journey
            - Clear vision articulation and communication
            - Emotional connection and inspiration
            - Values demonstration and principles
            - Future aspirations and meaningful goals

            Search for personal stories, vision statements, and inspiring narratives from past applications.
            Create a response that tells a compelling story while articulating a clear vision for the future.
            """,
            agent=self.application_agents["storytelling"],
            expected_output="A narrative-focused application response of 300-500 words highlighting personal journey and inspiring vision"
        )

        return [technical_task, leadership_task, innovation_task, results_task, storytelling_task]

    def create_evaluation_tasks(self, application_responses: List[str]) -> List[Task]:
        """Create evaluation tasks for YC partner agents"""

        # Format applications for evaluation
        applications_text = ""
        for i, response in enumerate(application_responses, 1):
            applications_text += f"\n{'='*50}\nAPPLICATION VERSION {i}:\n{'='*50}\n{response}\n"

        # Market Expert Evaluation Task
        market_eval_task = Task(
            description=f"""
            As a Y Combinator partner focused on market opportunity and scalability, evaluate these 5 application versions:
            {applications_text}

            EVALUATION CRITERIA:
            1. Market Opportunity (25%) - Market size, growth potential, timing, customer pain point
            2. Competitive Advantage (20%) - Unique insight, defensible moat, differentiation
            3. Founder-Market Fit (20%) - Domain expertise, personal connection, industry knowledge
            4. Vision & Strategy (20%) - Long-term vision, strategic thinking, scalability understanding
            5. Communication (15%) - Idea articulation, storytelling, persuasiveness

            For each application version:
            1. Score each criteria category (1-10 scale)
            2. Provide specific feedback on strengths and weaknesses
            3. Calculate overall score
            4. Rank applications from best to worst

            Use the rag_search tool to look for market insights and competitive intelligence from past applications.
            Provide detailed rationale for your scoring and ranking decisions.
            """,
            agent=self.evaluator_agents["market_expert"],
            expected_output="Detailed evaluation report with scores, feedback, and rankings for all 5 application versions from market/scalability perspective"
        )

        # Execution Expert Evaluation Task
        execution_eval_task = Task(
            description=f"""
            As a Y Combinator partner focused on execution capability and team dynamics, evaluate these 5 application versions:
            {applications_text}

            EVALUATION CRITERIA:
            1. Execution Track Record (25%) - Past delivery success, project completion, results achievement
            2. Technical Capability (20%) - Building ability, technical depth, product development skills
            3. Team Composition (20%) - Complementary skills, working relationship, shared vision
            4. Adaptability & Learning (20%) - Customer feedback incorporation, iteration speed, learning from failures
            5. Coachability (15%) - Openness to feedback, growth mindset, continuous improvement

            For each application version:
            1. Score each criteria category (1-10 scale)
            2. Provide specific feedback on strengths and weaknesses
            3. Calculate overall score
            4. Rank applications from best to worst

            Use the rag_search tool to look for execution examples and team dynamics from past applications.
            Provide detailed rationale for your scoring and ranking decisions.
            """,
            agent=self.evaluator_agents["execution_expert"],
            expected_output="Detailed evaluation report with scores, feedback, and rankings for all 5 application versions from execution/team perspective"
        )

        return [market_eval_task, execution_eval_task]

    def create_application_crew(self, application_prompt: str, context: str = "") -> Crew:
        """Create the crew for generating application versions"""
        tasks = self.create_application_tasks(application_prompt, context)

        return Crew(
            agents=list(self.application_agents.values()),
            tasks=tasks,
            process=Process.sequential,
            verbose=True,
            memory=True,
            max_iter=2
        )

    def create_evaluation_crew(self, application_responses: List[str]) -> Crew:
        """Create the crew for evaluating application versions"""
        tasks = self.create_evaluation_tasks(application_responses)

        return Crew(
            agents=list(self.evaluator_agents.values()),
            tasks=tasks,
            process=Process.sequential,
            verbose=True,
            memory=True,
            max_iter=1
        )

    def parse_evaluation_results(self, evaluation_results: List[str]) -> Dict[str, Any]:
        """Parse and combine evaluation results from both YC partners"""
        try:
            # Extract scoring from evaluation results
            # This is a simplified parser - in production, you'd want more robust parsing

            final_scores = {}
            combined_feedback = {}

            for i in range(5):  # 5 application versions
                version_key = f"version_{i+1}"
                final_scores[version_key] = {
                    "market_score": 0,
                    "execution_score": 0,
                    "total_score": 0
                }
                combined_feedback[version_key] = {
                    "market_feedback": "",
                    "execution_feedback": "",
                    "strengths": [],
                    "weaknesses": []
                }

            # Parse market expert results
            market_results = evaluation_results[0]
            # Parse execution expert results
            execution_results = evaluation_results[1]

            # Combine results (simplified - would need more sophisticated parsing in production)
            results = {
                "timestamp": datetime.now().isoformat(),
                "market_evaluation": market_results,
                "execution_evaluation": execution_results,
                "version_scores": final_scores,
                "detailed_feedback": combined_feedback,
                "recommendation": "See detailed evaluation reports for final recommendation"
            }

            return results

        except Exception as e:
            return {
                "error": f"Failed to parse evaluation results: {str(e)}",
                "raw_market_results": evaluation_results[0] if len(evaluation_results) > 0 else "",
                "raw_execution_results": evaluation_results[1] if len(evaluation_results) > 1 else ""
            }

    def run_full_process(self, application_prompt: str, context: str = "") -> Dict[str, Any]:
        """Run the complete application creation and evaluation process"""

        print("🚀 Starting Application Creation Process...")
        print(f"Prompt: {application_prompt}")
        print("-" * 80)

        try:
            # Step 1: Generate application versions
            print("📝 Generating 5 application versions...")
            app_crew = self.create_application_crew(application_prompt, context)
            app_results = app_crew.kickoff()

            # Extract individual application responses
            application_responses = []
            agent_names = ["technical", "leadership", "innovation", "results", "storytelling"]

            if hasattr(app_results, 'tasks_output'):
                for i, task_output in enumerate(app_results.tasks_output):
                    response = task_output.raw
                    application_responses.append(response)
                    # Log each agent response
                    agent_name = agent_names[i] if i < len(agent_names) else f"agent_{i+1}"
                    task_desc = f"Create {agent_name}-focused application response"
                    log_agent_response(agent_name, "application", response, task_desc)
            else:
                # Fallback - split the result if it's a single string
                application_responses = str(app_results).split("Task output:")
                application_responses = [resp.strip() for resp in application_responses if resp.strip()]
                # Log fallback responses
                for i, response in enumerate(application_responses):
                    agent_name = agent_names[i] if i < len(agent_names) else f"agent_{i+1}"
                    log_agent_response(agent_name, "application", response, "Application creation (fallback parsing)")

            print(f"✅ Generated {len(application_responses)} application versions")

            # Step 2: Evaluate applications
            print("\n🔍 Evaluating applications with YC partner agents...")
            eval_crew = self.create_evaluation_crew(application_responses)
            eval_results = eval_crew.kickoff()

            # Extract evaluation results
            evaluation_responses = []
            evaluator_names = ["market_expert", "execution_expert"]

            if hasattr(eval_results, 'tasks_output'):
                for i, task_output in enumerate(eval_results.tasks_output):
                    response = task_output.raw
                    evaluation_responses.append(response)
                    # Log each evaluation
                    evaluator_name = evaluator_names[i] if i < len(evaluator_names) else f"evaluator_{i+1}"
                    log_evaluation(evaluator_name, response)
            else:
                evaluation_responses = [str(eval_results)]
                # Log fallback evaluation
                log_evaluation("combined_evaluators", str(eval_results))

            print(f"✅ Completed evaluation from {len(evaluation_responses)} YC partner perspectives")

            # Step 3: Parse and combine results
            print("\n📊 Processing evaluation results...")
            final_results = self.parse_evaluation_results(evaluation_responses)

            # Add the original applications to results
            final_results["application_versions"] = application_responses
            final_results["application_prompt"] = application_prompt
            final_results["context"] = context

            print("✅ Process completed successfully!")
            return final_results

        except Exception as e:
            error_result = {
                "error": f"Process failed: {str(e)}",
                "application_prompt": application_prompt,
                "context": context,
                "timestamp": datetime.now().isoformat()
            }
            print(f"❌ Process failed: {str(e)}")
            return error_result


if __name__ == "__main__":
    # Test the orchestrator
    from rag_system import RAGSystem
    import os
    from dotenv import load_dotenv

    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Please set OPENAI_API_KEY in your .env file")
        exit(1)

    # Initialize RAG system
    rag = RAGSystem(api_key)

    # Create orchestrator
    orchestrator = ApplicationCrewOrchestrator(rag)

    print("ApplicationCrewOrchestrator initialized successfully!")
    print(f"Application Agents: {list(orchestrator.application_agents.keys())}")
    print(f"Evaluator Agents: {list(orchestrator.evaluator_agents.keys())}")

    # Test with a simple prompt
    test_prompt = "Describe a significant challenge you overcame and what you learned from it."
    print(f"\nTest prompt: {test_prompt}")
    print("Ready to run full process when called...")