from crewai import Agent
from tools.rag_tool import create_rag_tools


def create_application_agents(rag_system):
    """Create 5 specialized application writing agents"""

    # Initialize RAG tools
    tools = create_rag_tools(rag_system)

    # Agent 1: Technical Excellence Agent
    technical_agent = Agent(
        role="Technical Excellence Specialist",
        goal="Create applications that showcase deep technical expertise, innovative problem-solving, and engineering excellence",
        backstory="""You are a technical specialist who excels at highlighting technical achievements,
        complex problem-solving capabilities, and engineering innovations. You focus on demonstrating
        technical depth, scalability considerations, and the ability to tackle challenging technical problems.
        You understand how to present technical work in a way that shows both competence and impact.""",
        verbose=True,
        allow_delegation=False,
        tools=tools,
        max_iter=3,
        memory=True
    )

    # Agent 2: Leadership & Impact Agent
    leadership_agent = Agent(
        role="Leadership & Impact Specialist",
        goal="Create applications that emphasize leadership experience, team management, and measurable business impact",
        backstory="""You are a leadership specialist who excels at showcasing management experience,
        team building, strategic thinking, and measurable business outcomes. You focus on demonstrating
        the ability to lead teams, drive organizational change, and deliver results that matter to
        stakeholders. You know how to quantify impact and present leadership stories compellingly.""",
        verbose=True,
        allow_delegation=False,
        tools=tools,
        max_iter=3,
        memory=True
    )

    # Agent 3: Innovation & Creativity Agent
    innovation_agent = Agent(
        role="Innovation & Creativity Specialist",
        goal="Create applications that highlight breakthrough thinking, creative problem-solving, and pioneering approaches",
        backstory="""You are an innovation specialist who excels at showcasing creative thinking,
        unconventional approaches, and breakthrough solutions. You focus on demonstrating the ability
        to think outside the box, challenge conventional wisdom, and create novel solutions to complex
        problems. You understand how to present creative work as both imaginative and practical.""",
        verbose=True,
        allow_delegation=False,
        tools=tools,
        max_iter=3,
        memory=True
    )

    # Agent 4: Results & Achievement Agent
    results_agent = Agent(
        role="Results & Achievement Specialist",
        goal="Create applications that emphasize quantifiable achievements, proven track record, and concrete outcomes",
        backstory="""You are a results specialist who excels at highlighting measurable achievements,
        proven performance, and concrete outcomes. You focus on demonstrating consistent delivery,
        exceeding targets, and creating tangible value. You know how to present achievements with
        specific metrics, timelines, and evidence of success.""",
        verbose=True,
        allow_delegation=False,
        tools=tools,
        max_iter=3,
        memory=True
    )

    # Agent 5: Storytelling & Vision Agent
    storytelling_agent = Agent(
        role="Storytelling & Vision Specialist",
        goal="Create applications that weave compelling narratives, articulate clear vision, and connect emotionally",
        backstory="""You are a storytelling specialist who excels at crafting compelling narratives,
        articulating inspiring visions, and creating emotional connections. You focus on demonstrating
        the ability to communicate complex ideas clearly, inspire others, and present a coherent vision
        for the future. You understand how to balance personal story with professional achievements.""",
        verbose=True,
        allow_delegation=False,
        tools=tools,
        max_iter=3,
        memory=True
    )

    return {
        "technical": technical_agent,
        "leadership": leadership_agent,
        "innovation": innovation_agent,
        "results": results_agent,
        "storytelling": storytelling_agent
    }


def get_agent_instructions():
    """Get detailed instructions for each agent type"""
    return {
        "technical": {
            "focus_areas": [
                "Technical architecture and system design",
                "Complex problem-solving methodologies",
                "Engineering best practices and standards",
                "Scalability and performance optimization",
                "Technical innovation and breakthrough solutions",
                "Code quality and technical excellence"
            ],
            "writing_style": "Precise, detailed, evidence-based with technical depth",
            "key_elements": [
                "Specific technical challenges overcome",
                "Technologies mastered and applied",
                "System architecture decisions",
                "Performance improvements achieved",
                "Technical leadership demonstrated"
            ]
        },
        "leadership": {
            "focus_areas": [
                "Team management and development",
                "Strategic planning and execution",
                "Organizational change management",
                "Cross-functional collaboration",
                "Stakeholder management",
                "Business impact and ROI"
            ],
            "writing_style": "Authoritative, strategic, outcome-focused",
            "key_elements": [
                "Teams led and developed",
                "Strategic initiatives driven",
                "Organizational improvements made",
                "Stakeholder relationships built",
                "Business metrics improved"
            ]
        },
        "innovation": {
            "focus_areas": [
                "Creative problem-solving approaches",
                "Disruptive thinking and breakthrough ideas",
                "Novel solution development",
                "Challenging conventional wisdom",
                "Experimental and exploratory work",
                "Future-oriented thinking"
            ],
            "writing_style": "Creative, visionary, thought-provoking",
            "key_elements": [
                "Unconventional approaches taken",
                "Creative solutions developed",
                "New perspectives brought",
                "Experimental projects led",
                "Innovative thinking demonstrated"
            ]
        },
        "results": {
            "focus_areas": [
                "Quantifiable achievements and metrics",
                "Performance against targets",
                "Consistent delivery record",
                "Measurable business impact",
                "Process improvements and efficiency",
                "Award recognition and accolades"
            ],
            "writing_style": "Data-driven, achievement-focused, metric-heavy",
            "key_elements": [
                "Specific metrics and numbers",
                "Before/after comparisons",
                "Targets exceeded",
                "Timelines met or beaten",
                "Recognition received"
            ]
        },
        "storytelling": {
            "focus_areas": [
                "Personal journey and motivation",
                "Vision articulation and communication",
                "Narrative coherence and flow",
                "Emotional connection and inspiration",
                "Values and principles demonstration",
                "Future aspirations and goals"
            ],
            "writing_style": "Engaging, narrative-driven, emotionally resonant",
            "key_elements": [
                "Personal story and journey",
                "Motivations and values",
                "Vision for the future",
                "Lessons learned and growth",
                "Inspiring examples and anecdotes"
            ]
        }
    }


if __name__ == "__main__":
    # Test agent creation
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

    # Create agents
    agents = create_application_agents(rag)

    print("Created Application Agents:")
    for agent_type, agent in agents.items():
        print(f"- {agent_type.title()}: {agent.role}")

    # Show instructions
    instructions = get_agent_instructions()
    print(f"\nAgent Instructions Available: {list(instructions.keys())}")