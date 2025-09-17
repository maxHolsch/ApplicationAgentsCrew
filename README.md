# Application Filler-Outer with CrewAI

Hi Y'all! Please start here for my application answerer!

The idea is that is's built to be a club/job application writing assistant powered by CrewAI that uses RAG (Retrieval-Augmented Generation) to search through your past applications and creates multiple versions using specialized AI agents, then evaluates them using simulated YC partner agents to select the best version. I haven't included my specific applications in what I'm sharing here, but feel free to put your own into this! Hope you enjoy:)


Built with documentation + code assistance of Claude. I tried to build this with getting the best understanding I could of crew.ai, and how organizing crews works. If there are any issues with this whatsoever I am more than happy to write this assignment by hand, just figured I could get more experience with orchestrating multiple agents this way. Please go into the application logs to see the best version.

## Features

- **RAG Search System**: Indexes and searches through PDF, TXT, and MD application files
- **5 Specialized Application Agents**:
  - Technical Excellence Specialist
  - Leadership & Impact Specialist
  - Innovation & Creativity Specialist
  - Results & Achievement Specialist
  - Storytelling & Vision Specialist
- **2 YC Partner Evaluator Agents**:
  - Market & Scalability Expert
  - Execution & Team Expert
- **Intelligent Evaluation**: Scores and ranks applications using YC-style criteria
- **Interactive CLI**: Easy-to-use command line interface

## Installation

1. **Clone and navigate to the project:**
   ```bash
   cd "application_filler"
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your OpenAI API key:**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

4. **Place your past applications in the `Applications/` folder**
   - Supports PDF, TXT, and MD files
   - The system will automatically index all files in this directory

## Quick Start

1. **Initialize the system:**
   ```bash
   python main.py --init
   ```

2. **Create an application:**
   ```bash
   python main.py --prompt "Tell us about a significant challenge you overcame and what you learned from it."
   ```

3. **Search past applications:**
   ```bash
   python main.py --search "innovation and creativity"
   ```

4. **Interactive mode:**
   ```bash
   python main.py --interactive
   ```

## Usage Examples

### Command Line Usage

```bash
# Initialize the system (indexes your applications)
python main.py --init

# Force reindex if you've added new applications
python main.py --reindex

# Create an application response
python main.py --prompt "Describe your most impactful project" --context "This is for a fellowship application"

# Search through past applications
python main.py --search "technical leadership"

# View system statistics
python main.py --stats
```

### Interactive Mode

```bash
python main.py --interactive

> create Tell us about your background and what drives you
> search machine learning projects
> stats
> quit
```

## How It Works

1. **Document Indexing**: The system scans your `Applications/` folder and indexes all PDF, TXT, and MD files using ChromaDB for vector search.

2. **Application Generation**: When given a prompt, 5 specialized agents each create a different version of the application:
   - **Technical Agent**: Focuses on engineering excellence and technical depth
   - **Leadership Agent**: Emphasizes management experience and business impact
   - **Innovation Agent**: Highlights creative problem-solving and breakthrough thinking
   - **Results Agent**: Showcases quantifiable achievements and proven track record
   - **Storytelling Agent**: Crafts compelling narratives and articulates vision

3. **RAG-Enhanced Creation**: Each agent uses RAG tools to search through your past applications for relevant examples, experiences, and content.

4. **Expert Evaluation**: Two YC partner-style agents evaluate all versions:
   - **Market Expert**: Evaluates market opportunity, scalability, and founder-market fit
   - **Execution Expert**: Assesses execution capability, team dynamics, and delivery ability

5. **Scoring and Selection**: Applications are scored on multiple criteria and ranked to identify the best version.

## Project Structure

```
application_filler/
├── main.py                 # Main CLI application
├── rag_system.py          # RAG search and indexing system
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── agents/
│   ├── application_agents.py  # 5 application creator agents
│   └── evaluator_agents.py    # 2 YC partner evaluator agents
├── tools/
│   ├── document_loader.py     # PDF/TXT/MD file processing
│   └── rag_tool.py           # RAG search tools for agents
├── workflows/
│   └── application_crew.py   # CrewAI orchestration
└── Applications/         # Your past applications (PDF/TXT/MD)
```

## Configuration

### Environment Variables (.env)
```bash
OPENAI_API_KEY=your_openai_api_key_here
```

### Application Files
Place your past applications in the `Applications/` folder:
- **PDF files**: Cover letters, application essays, etc.
- **TXT files**: Plain text applications
- **MD files**: Markdown formatted applications

## Advanced Usage

### Custom Application Context
```bash
python main.py --prompt "Your prompt here" --context "Additional context about the application type, company, or specific requirements"
```

### Programmatic Usage
```python
from main import ApplicationFillerOuter

# Initialize
app = ApplicationFillerOuter(api_key)
app.initialize()

# Create application
results = app.create_application(
    prompt="Tell us about your most significant achievement",
    context="This is for a startup accelerator application"
)

# Display results
app.display_results_summary(results)
```

## Output

The system generates:
- **5 Application Versions**: Each with a different focus and style
- **Detailed Evaluations**: From both YC partner perspectives
- **Scoring Reports**: With specific feedback and rankings
- **Final Recommendation**: The highest-rated application version
- **Saved Results**: JSON files with complete results for future reference

## Troubleshooting

### Common Issues

1. **No documents found**: Ensure your applications are in the `Applications/` folder with supported file extensions (.pdf, .txt, .md)

2. **OpenAI API errors**: Check your API key and ensure you have sufficient credits

3. **PDF extraction issues**: Some PDFs may not extract text properly. Try converting to TXT or MD format.

4. **Empty application files**: The system skips empty files. Ensure your applications have content.

### Debug Mode

Run with more verbose output:
```bash
python main.py --prompt "Your prompt" --context "debug mode"
```

## Contributing

This is a specialized tool for personal application writing. Feel free to fork and modify for your specific needs.

## License

MIT License - see LICENSE file for details.

## Requirements

- Python 3.8+
- OpenAI API key
- Past application documents (PDF/TXT/MD)
- ~500MB disk space for vector database

---

**Note**: This tool is designed to help you leverage your past application content and experiences. It's meant to assist in creating compelling applications by drawing from your actual background and achievements documented in previous applications.
