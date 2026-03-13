🏢 AI Procurement Agent

An intelligent, asynchronous Python agent designed to automate the procurement pipeline. This tool ingests complex, multi-page financial documents (like invoices and purchase orders), parses them using advanced llama parser, and utilizes Large Language Models (LLMs) to extract clean, structured data for downstream processing.

✨ Features

1-Intelligent Document Parsing: Utilizes `LlamaParse` to convert complex PDFs (including tables) into structured Markdown.
2-Structured Data Extraction: Uses LLMs with strict output schemas (`with_structured_output`) to ensure reliable, database-ready JSON extraction (e.g., extracting items, quantities, and totals accurately)
3-Asynchronous Processing: Built with `asyncio` to handle large volumes of documents concurrently, drastically reducing processing time.
4-Volume & Load Testing Ready: Includes built-in scripts to generate thousands of mock invoices (varying from simple to highly complex multi-page documents) to stress-test your ingestion queue.

🛠️ Prerequisites
Python 3.9 or higher
Valid API keys for your chosen LLM (e.g., OpenAI, Gemini) and LlamaParse.

🚀 Installation

1. Clone the repository:

   git clone [https://github.com/EngNumanAli/procurement-agent.git](https://github.com/EngNumanAli/procurement-agent.git)
   cd procurement-agent
   Create a virtual environment (Recommended):

Bash
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
Install dependencies:

Bash
     pip install -r requirements.txt
⚙️ Configuration

This project uses python-dotenv to manage sensitive API keys.

Create a .env file in the root directory:

Bash
touch .env
Add your environment variables to the .env file:

Ini, TOML
LLM_API_KEY=your_llm_api_key_here
LLAMAPARSE_API_KEY=your_llamaparse_api_key_here
💻 Usage
1. Generating Test Data
To test the system, you can generate a batch of synthetic invoices with varying complexities:

Bash
python generate_test_data.py
This will populate the complex_test_invoices/ directory with PDF files.

2. Running the Extraction Agent
To run the main agent that parses the documents and extracts structured data:this is the backend fastapi of the  project
Bash
python main.py
3-Running the Frontend of the  Agent
streamlit run app.py
Author 
Numan ALi
