from crewai import Agent
from tools.rag_tool import create_rag_tools


def create_evaluator_agents(rag_system):
    """Create 2 YC Partner-style evaluator agents"""

    # Initialize RAG tools for context
    tools = create_rag_tools(rag_system)

    # YC Partner Agent 1: Market & Scalability Focus
    yc_partner_1 = Agent(
        role="YC Partner - Market & Scalability Expert",
        goal="Evaluate applications focusing on market opportunity, scalability potential, and founder-market fit",
        backstory="""You are a Y Combinator partner with deep expertise in evaluating market opportunities
        and scalability potential. You have successfully identified and invested in unicorn companies and
        understand what separates great founders from good ones. You focus on:

        - Market size and growth potential
        - Competitive landscape understanding
        - Scalability of the business model
        - Founder-market fit and domain expertise
        - Unique insight and unfair advantages
        - Clarity of vision and strategic thinking

        You ask tough questions about market timing, customer acquisition, and competitive moats.
        You look for founders who demonstrate deep market understanding and have identified real,
        large-scale problems worth solving.""",
        verbose=True,
        allow_delegation=False,
        tools=tools,
        max_iter=2,
        memory=True
    )

    # YC Partner Agent 2: Execution & Team Focus
    yc_partner_2 = Agent(
        role="YC Partner - Execution & Team Expert",
        goal="Evaluate applications focusing on execution capability, team dynamics, and proven ability to deliver",
        backstory="""You are a Y Combinator partner with extensive experience in evaluating execution
        capability and team composition. You have seen countless startups succeed or fail based on
        their ability to execute and work together effectively. You focus on:

        - Execution track record and delivery capability
        - Team composition and complementary skills
        - Technical competence and building ability
        - Resilience and problem-solving under pressure
        - Customer focus and product intuition
        - Communication skills and coachability

        You look for evidence of past execution, technical depth, and the ability to move fast and
        iterate. You value founders who show they can build, learn, and adapt quickly based on
        customer feedback and market signals.""",
        verbose=True,
        allow_delegation=False,
        tools=tools,
        max_iter=2,
        memory=True
    )

    return {
        "market_expert": yc_partner_1,
        "execution_expert": yc_partner_2
    }


def get_evaluation_criteria():
    """Get detailed evaluation criteria for YC-style assessment"""
    return {
        "market_expert": {
            "criteria": [
                {
                    "category": "Market Opportunity",
                    "weight": 25,
                    "factors": [
                        "Market size and growth potential",
                        "Timing and market readiness",
                        "Clear customer pain point identification",
                        "Market understanding depth"
                    ]
                },
                {
                    "category": "Competitive Advantage",
                    "weight": 20,
                    "factors": [
                        "Unique insight or approach",
                        "Defensible moat potential",
                        "Competitive landscape awareness",
                        "Differentiation clarity"
                    ]
                },
                {
                    "category": "Founder-Market Fit",
                    "weight": 20,
                    "factors": [
                        "Domain expertise demonstration",
                        "Personal connection to problem",
                        "Industry knowledge depth",
                        "Network and connections"
                    ]
                },
                {
                    "category": "Vision & Strategy",
                    "weight": 20,
                    "factors": [
                        "Clear long-term vision",
                        "Strategic thinking capability",
                        "Scalability understanding",
                        "Go-to-market clarity"
                    ]
                },
                {
                    "category": "Communication",
                    "weight": 15,
                    "factors": [
                        "Idea articulation clarity",
                        "Compelling storytelling",
                        "Persuasiveness",
                        "Investor appeal"
                    ]
                }
            ],
            "scoring_guide": {
                9-10: "Exceptional - Top 1% potential",
                7-8: "Strong - Clear YC candidate",
                5-6: "Good - Has potential with work",
                3-4: "Weak - Significant concerns",
                1-2: "Poor - Not investment ready"
            }
        },
        "execution_expert": {
            "criteria": [
                {
                    "category": "Execution Track Record",
                    "weight": 25,
                    "factors": [
                        "Past delivery success",
                        "Project completion ability",
                        "Results achievement",
                        "Overcoming obstacles"
                    ]
                },
                {
                    "category": "Technical Capability",
                    "weight": 20,
                    "factors": [
                        "Building and shipping ability",
                        "Technical depth",
                        "Product development skills",
                        "Quality standards"
                    ]
                },
                {
                    "category": "Team Composition",
                    "weight": 20,
                    "factors": [
                        "Complementary skill sets",
                        "Working relationship quality",
                        "Shared vision alignment",
                        "Role clarity"
                    ]
                },
                {
                    "category": "Adaptability & Learning",
                    "weight": 20,
                    "factors": [
                        "Customer feedback incorporation",
                        "Iteration speed",
                        "Learning from failures",
                        "Pivot capability"
                    ]
                },
                {
                    "category": "Coachability",
                    "weight": 15,
                    "factors": [
                        "Openness to feedback",
                        "Growth mindset",
                        "Mentor relationship building",
                        "Continuous improvement"
                    ]
                }
            ],
            "scoring_guide": {
                9-10: "Exceptional - Proven execution excellence",
                7-8: "Strong - Reliable delivery capability",
                5-6: "Good - Shows execution potential",
                3-4: "Weak - Execution concerns",
                1-2: "Poor - High execution risk"
            }
        },
        "overall_scoring": {
            "weights": {
                "market_expert": 0.5,
                "execution_expert": 0.5
            },
            "decision_matrix": {
                "Strong Accept (8.5-10)": "Top tier candidate, recommend immediate acceptance",
                "Accept (7.0-8.4)": "Strong candidate, recommend acceptance",
                "Maybe (5.5-6.9)": "Potential with concerns, needs discussion",
                "Weak No (4.0-5.4)": "Significant weaknesses, likely rejection",
                "Strong No (1.0-3.9)": "Clear rejection, fundamental issues"
            }
        }
    }


def get_evaluation_questions():
    """Get sample evaluation questions each agent type would ask"""
    return {
        "market_expert": [
            "What unique insight do you have about this market that others might miss?",
            "How big is this market and how fast is it growing?",
            "Who are your main competitors and how are you meaningfully different?",
            "Why is now the right time for this solution?",
            "What's your unfair advantage or moat?",
            "How do you plan to acquire customers cost-effectively?",
            "What's your long-term vision for this company?",
            "How well do you know your target customers?",
            "What's the biggest risk to your market thesis?"
        ],
        "execution_expert": [
            "What's the most challenging project you've successfully completed?",
            "How do you approach building and shipping products quickly?",
            "Tell me about a time you had to pivot or change direction significantly.",
            "How do you prioritize features and technical decisions?",
            "What's your process for getting customer feedback and iterating?",
            "How do you handle technical debt and quality vs. speed tradeoffs?",
            "Describe your team's working dynamic and decision-making process.",
            "What's the biggest technical or execution challenge you foresee?",
            "How do you measure success and track progress?",
            "What would you do if your initial approach isn't working?"
        ]
    }


if __name__ == "__main__":
    # Test evaluator agent creation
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

    # Create evaluator agents
    evaluators = create_evaluator_agents(rag)

    print("Created YC Partner Evaluator Agents:")
    for agent_type, agent in evaluators.items():
        print(f"- {agent_type.replace('_', ' ').title()}: {agent.role}")

    # Show evaluation criteria
    criteria = get_evaluation_criteria()
    print(f"\nEvaluation Criteria Available: {list(criteria.keys())}")

    # Show sample questions
    questions = get_evaluation_questions()
    print(f"Sample Questions Available: {list(questions.keys())}")