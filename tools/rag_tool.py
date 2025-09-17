from crewai.tools.base_tool import BaseTool
from typing import Type, Any
from pydantic import BaseModel, Field
from rag_system import RAGSystem


class RAGSearchInput(BaseModel):
    """Input schema for RAG search tool"""
    query: str = Field(..., description="Search query to find relevant application content")
    document_type: str = Field(default=None, description="Filter by document type (pdf, txt, md). Leave empty for all types.")
    max_results: int = Field(default=10, description="Maximum number of results to return")


class RAGSearchTool(BaseTool):
    """Tool for searching through past application documents using RAG"""

    name: str = "rag_search"
    description: str = (
        "Search through indexed application documents to find relevant content. "
        "Use this tool to find examples, phrases, experiences, or ideas from past applications "
        "that could be useful for creating new applications. You can filter by document type "
        "(pdf, txt, md) or search across all documents."
    )
    args_schema: Type[BaseModel] = RAGSearchInput
    rag_system: RAGSystem = Field(exclude=True)

    def __init__(self, rag_system: RAGSystem, **data):
        super().__init__(rag_system=rag_system, **data)

    def _run(self, query: str, document_type: str = None, max_results: int = 10) -> str:
        """Execute the RAG search"""
        try:
            # Perform search
            results = self.rag_system.search(
                query=query,
                n_results=max_results,
                document_type=document_type
            )

            if not results:
                return f"No relevant content found for query: '{query}'"

            # Format results for the agent
            formatted_output = f"Found {len(results)} relevant pieces of content for query: '{query}'\n\n"

            for i, result in enumerate(results, 1):
                metadata = result['metadata']
                content = result['content']
                relevance = result['relevance_score']

                formatted_output += f"Result {i} (Relevance: {relevance:.3f}):\n"
                formatted_output += f"Source: {metadata['filename']} ({metadata['type']})\n"
                formatted_output += f"Content: {content}\n"
                formatted_output += "-" * 80 + "\n\n"

            return formatted_output

        except Exception as e:
            return f"Error performing RAG search: {str(e)}"


class RAGContextTool(BaseTool):
    """Tool for getting comprehensive context from past applications"""

    name: str = "get_application_context"
    description: str = (
        "Get comprehensive context from past applications for a specific topic or theme. "
        "This tool provides a consolidated view of relevant content from multiple documents, "
        "ideal for understanding how certain topics were handled in previous applications."
    )
    args_schema: Type[BaseModel] = RAGSearchInput
    rag_system: RAGSystem = Field(exclude=True)

    def __init__(self, rag_system: RAGSystem, **data):
        super().__init__(rag_system=rag_system, **data)

    def _run(self, query: str, document_type: str = None, max_results: int = 15) -> str:
        """Get contextual information from past applications"""
        try:
            # Get relevant context with token management
            context = self.rag_system.get_relevant_context(
                query=query,
                max_tokens=3000  # Reasonable limit for context
            )

            if not context:
                return f"No relevant context found for: '{query}'"

            formatted_output = f"CONTEXTUAL INFORMATION FOR: '{query}'\n"
            formatted_output += "=" * 60 + "\n\n"
            formatted_output += context
            formatted_output += "\n\n" + "=" * 60
            formatted_output += "\nThis context shows how similar topics were addressed in past applications."

            return formatted_output

        except Exception as e:
            return f"Error getting application context: {str(e)}"


def create_rag_tools(rag_system: RAGSystem):
    """Factory function to create RAG tools with the provided system"""
    search_tool = RAGSearchTool(rag_system=rag_system)
    context_tool = RAGContextTool(rag_system=rag_system)
    return [search_tool, context_tool]


if __name__ == "__main__":
    # Test the RAG tools
    import os
    from dotenv import load_dotenv

    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Please set OPENAI_API_KEY in your .env file")
        exit(1)

    # Initialize RAG system
    from rag_system import RAGSystem
    rag = RAGSystem(api_key)
    rag.create_collection()

    # Test tools
    tools = create_rag_tools(rag)
    search_tool, context_tool = tools

    print("Testing RAG Search Tool:")
    search_result = search_tool._run("innovation and creativity", max_results=3)
    print(search_result)

    print("\n" + "="*80 + "\n")

    # Test context
    print("Testing RAG Context Tool:")
    context_result = context_tool._run("problem solving approach")
    print(context_result)