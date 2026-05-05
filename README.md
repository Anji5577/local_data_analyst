# 🔎 GPT Researcher

**GPT Researcher is the first open-source autonomous research agent designed for comprehensive web and local research on any given task.**

The agent produces detailed, factual, and unbiased research reports with citations. GPT Researcher provides a full suite of customization options to create tailor-made and domain-specific research agents. Inspired by recent advances in [Plan-and-Solve](https://arxiv.org/abs/2305.04091) and [RAG](https://arxiv.org/abs/2005.11401), GPT Researcher addresses misinformation, speed, and reliability by offering stable performance through parallelized agent workflows.

**Our mission is to empower individuals and organizations with accurate, unbiased, and factual information through AI.**

---

## 🌟 Key Features

- 📝 **Detailed Reports**: Generate research reports exceeding 2,000 words using over 20 web and local sources.
- 🖼️ **AI Image Generation**: Automatically generate and embed inline illustrations using Google Gemini (Nano Banana).
- 📂 **Local Document Research**: Conduct research based on PDF, CSV, Excel, Markdown, and Word documents.
- 📊 **Data Analyst Flow**: Optimized for local document analysis and insights using Ollama and other local models.
- 👪 **Multi-Agent Teams**: Specialized agents (Planner, Researcher, Editor, Reviewer, etc.) working together using LangGraph and AG2.
- 🚀 **Deep Research**: Advanced recursive research workflow for exploring topics with unprecedented depth and breadth.
- 🖥️ **Flexible Frontend**: Choose between a lightweight static UI or a feature-rich NextJS application.
- 🔍 **Hybrid Search**: Supports hybrid web + local research using MCP (Machine Conversation Protocol).
- 📄 **Multi-Format Export**: Export reports to PDF, Word, and Markdown.

---

## 🏗️ Architecture

GPT Researcher utilizes a 'Planner-Execution' architecture:
1. **Planner**: Analyzes the research query and generates a set of research questions.
2. **Execution Agents**: Gather information for each sub-topic through specialized crawlers and search tools.
3. **Editor/Reviewer**: Validates, revises, and synthesizes the findings.
4. **Publisher**: Aggregates all insights into a professional, formatted report.

---

## ⚙️ Getting Started

### 1. Prerequisites
- Python 3.10 or later
- Node.js v18+ (for NextJS frontend)
- API keys for LLM (OpenAI, Claude, etc.) and Search (Tavily, etc.)

### 2. Installation

Clone the repository and install backend dependencies:
```bash
git clone https://github.com/YOUR_USER/YOUR_REPO.git
cd gpt-researcher
pip install -r requirements.txt
```

### 3. Environment Setup
Create a `.env` file in the root directory:
```bash
OPENAI_API_KEY={Your OpenAI API Key}
TAVILY_API_KEY={Your Tavily API Key}

# Optional: Enable Local Documents
DOC_PATH="./my-docs"

# Optional: Enable Image Generation
IMAGE_GENERATION_ENABLED=true
GOOGLE_API_KEY={Your Google API Key}
```

### 4. Run the Application

**Start the Backend:**
```bash
python -m uvicorn main:app --reload
```
The server will be available at `http://localhost:8000`.

**Start the NextJS Frontend:**
```bash
cd frontend/nextjs
npm install
npm run dev
```
The UI will be available at `http://localhost:3000`.

---

## 🐳 Run with Docker

Quickly spin up the entire stack using Docker Compose:
```bash
docker-compose up --build
```
This starts both the Python backend and the NextJS frontend.

---

## 🔧 Advanced Configuration

### Deep Research
Configure depth and breadth for comprehensive exploration:
```bash
export DEEP_RESEARCH_DEPTH=2
export DEEP_RESEARCH_BREADTH=4
```

### Multi-Agent Workflows
Check the `multi_agents/` and `multi_agents_ag2/` directories for advanced multi-actor research flows built with LangGraph and AG2.

---

## 🛡️ Disclaimer

GPT Researcher is an experimental application provided "as-is". It is designed for informational and academic purposes. Please monitor your API usage and costs when running extensive research tasks.

---

## ✉️ Support
Join our community on [Discord](https://discord.gg/QgZXvJAccX) or visit our [Documentation](https://docs.gptr.dev) for more information.
# local_data_analyst
