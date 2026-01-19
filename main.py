# main.py
import os
import requests
from fastapi import FastAPI
from pydantic import BaseModel
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Agentic Frameworks
from crewai import Agent, Task, Crew, LLM

# 1. INITIALIZATION
load_dotenv()
os.environ["OPENROUTER_API_KEY"] = os.getenv("OPENROUTER_API_KEY")

app = FastAPI()

class AnalysisRequest(BaseModel):
    url: str

# 2. INTELLIGENCE CONFIGURATION (OpenRouter)
openrouter_llm = LLM(
    model="openrouter/openai/gpt-oss-120b",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0.2
)

# 3. SCRAPING LAYER
def get_website_text(url):
    """Fetches and cleans website content for the Agent."""
    try:
        # Use a header to look like a real browser
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove non-content elements
        for element in soup(["script", "style", "nav", "footer", "header"]):
            element.decompose()

        return soup.get_text(separator=' ')[:4000]
    except Exception:
        return ""

# 4. ANALYSIS ENDPOINT
@app.post("/analyze")
async def analyze_link(request: AnalysisRequest):
    # Step 1: Scrape the data
    scraped_content = get_website_text(request.url)

    # Step 2: Run Agentic Workflow
    try:
        # Define the Analyst Agent
        analyst = Agent(
            role='Senior Market Intelligence Researcher',
            goal='Extract technical pros and cons from the provided text',
            backstory='Expert in tech market analysis and consumer psychology.',
            llm=openrouter_llm,
            verbose=True,
            allow_delegation=False
        )

        # Define the Task
        analysis_task = Task(
            description=f"Perform a deep analysis on this content: {scraped_content if scraped_content else request.url}",
            expected_output="A structured Markdown report with headers and professional bullet points.",
            agent=analyst
        )

        # Execute
        crew = Crew(agents=[analyst], tasks=[analysis_task])
        result = crew.kickoff()
        
        final_output = str(result.raw) if hasattr(result, 'raw') else str(result)
        return {"status": "success", "result": final_output}

    except Exception as e:
        return {"status": "error", "result": f"Analysis failed: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Pure Agentic Backend Online")
    uvicorn.run(app, host="127.0.0.1", port=8000)