"""
🔥 Roast Engine - Multi-Agent System
Built for viral, funny, and actually useful feedback
"""

from crewai import Agent, Task, Crew
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import List, Dict, Any
import openai
import os
from dotenv import load_dotenv

load_dotenv()

class AnalysisResult(BaseModel):
    """Structured output from analyzer agent"""
    content_type: str  # resume, idea, linkedin
    key_points: List[str]
    tone: str
    clarity_score: float
    uniqueness_score: float
    issues: List[str]

class RoastLine(BaseModel):
    """Single roast line with metadata"""
    text: str
    style: str  # meme, investor, dev, desi
    viral_potential: float  # 0-1
    harshness: float  # 0-1

class RoastResult(BaseModel):
    """Final roast output"""
    score: float
    roast_lines: List[RoastLine]
    reality_check: List[str]
    glow_up_plan: List[str]
    viral_rating: float

class AnalyzerInput(BaseModel):
    """Input for analyzer tool"""
    text: str = Field(description="Text to analyze (resume, idea, etc.)")

class AnalyzerTool(BaseTool):
    name: str = "Content Analyzer"
    description: str = "Analyzes content and extracts key insights"
    args_schema: AnalyzerInput
    
    def _run(self, text: str) -> Dict[str, Any]:
        """Analyze content and return structured insights"""
        
        prompt = f"""
        You are a content analyzer. Extract key insights from this text:
        
        TEXT: {text}
        
        Analyze and return:
        1. content_type: resume, startup_idea, linkedin, or other
        2. key_points: 3-5 main points/achievements/ideas
        3. tone: professional, casual, desperate, overconfident, etc.
        4. clarity_score: 0-10 (how clear is the main message)
        5. uniqueness_score: 0-10 (how unique/original is this)
        6. issues: list of main problems (generic, vague, no numbers, etc.)
        
        Return as JSON.
        """
        
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        import json
        return json.loads(response.choices[0].message.content)

# 🤖 AGENT DEFINITIONS

analyzer_agent = Agent(
    role="Content Analyzer",
    goal="Extract key insights and structure from user input",
    backstory="You're a expert analyst who can quickly identify strengths, weaknesses, and patterns in any content. You have a PhD in content analysis and 10 years of experience.",
    tools=[AnalyzerTool()],
    verbose=True,
    allow_delegation=False
)

meme_roaster_agent = Agent(
    role="Meme Roaster",
    goal="Create viral, meme-worthy roast lines that people want to share",
    backstory="You're a internet comedian who lives on Twitter, Instagram memes, and Reddit. You know exactly what makes content go viral. Your roasts are funny, relatable, and screenshot-worthy.",
    verbose=True,
    allow_delegation=False
)

investor_roaster_agent = Agent(
    role="Investor Roaster", 
    goal="Shark Tank style brutal feedback with business insight",
    backstory="You're a seasoned VC who's seen 10,000 pitches. You can spot flaws instantly and deliver brutal honesty with business wisdom. You're like Shark Tank judges but more honest.",
    verbose=True,
    allow_delegation=False
)

dev_roaster_agent = Agent(
    role="Developer Roaster",
    goal="Tech culture roasts with developer humor and references",
    backstory="You're a senior dev who's seen every 'weekend hackathon project' and 'ChatGPT-generated code'. You roast with Stack Overflow references, GitHub clichés, and tech sarcasm.",
    verbose=True,
    allow_delegation=False
)

desi_roaster_agent = Agent(
    role="Desi Roaster",
    goal="Indian context roasts with desi humor and cultural references",
    backstory="You're the cousin who gives brutally honest advice at family gatherings. You use desi references, placement season jokes, and 'jugaad' culture in your roasts.",
    verbose=True,
    allow_delegation=False
)

judge_agent = Agent(
    role="Roast Judge",
    goal="Select the best roast lines and score overall quality",
    backstory="You're the head judge at a comedy roast competition. You can identify what's genuinely funny vs what's just harsh. You score based on viral potential, accuracy, and humor.",
    verbose=True,
    allow_delegation=False
)

composer_agent = Agent(
    role="Response Composer",
    goal="Create final structured output with roast, score, and glow-up plan",
    backstory="You're an expert content strategist who knows how to package feedback in the most engaging way. You structure responses for maximum impact and shareability.",
    verbose=True,
    allow_delegation=False
)

# 🎯 TASK DEFINITIONS

def create_analyzer_task(text: str) -> Task:
    return Task(
        description=f"""
        Analyze this content and extract key insights:
        
        TEXT: {text}
        
        Provide structured analysis including:
        - Content type (resume, idea, LinkedIn, etc.)
        - Key points/achievements
        - Tone and style
        - Clarity and uniqueness scores
        - Main issues/problems
        
        Be thorough but concise.
        """,
        expected_output="Structured analysis with content type, scores, and issues",
        agent=analyzer_agent
    )

def create_roast_tasks(analysis: Dict[str, Any]) -> List[Task]:
    """Create parallel roast tasks for different personas"""
    
    context = f"""
    Content Analysis:
    - Type: {analysis.get('content_type', 'unknown')}
    - Key Points: {', '.join(analysis.get('key_points', []))}
    - Tone: {analysis.get('tone', 'unknown')}
    - Issues: {', '.join(analysis.get('issues', []))}
    - Clarity Score: {analysis.get('clarity_score', 0)}/10
    - Uniqueness Score: {analysis.get('uniqueness_score', 0)}/10
    """
    
    tasks = []
    
    # Meme Roaster Task
    meme_task = Task(
        description=f"""
        Create 3 viral meme-style roast lines based on this analysis:
        
        {context}
        
        Requirements:
        - Use internet meme references
        - Make it relatable and shareable
        - Include pop culture references (Netflix, IPL, etc.)
        - Keep it funny, not abusive
        - Make it screenshot-worthy
        
        Examples:
        "This resume looks like it was copy-pasted from a 'Top 10 Resume Templates' YouTube video at 2x speed."
        "This idea has less clarity than my WiFi during a power cut."
        """,
        expected_output="3 meme-style roast lines with viral potential",
        agent=meme_roaster_agent
    )
    tasks.append(meme_task)
    
    # Investor Roaster Task  
    investor_task = Task(
        description=f"""
        Create 3 Shark Tank style roast lines based on this analysis:
        
        {context}
        
        Requirements:
        - Use investor/judge language
        - Focus on business flaws
        - Include "I'm out" style dismissals
        - Sound like a real VC/Angel investor
        - Be brutally honest about business potential
        
        Examples:
        "I don't see a business, I see a feature looking for a problem. And for that reason... I'm out."
        "This startup idea feels like a rejected pitch from Shark Tank's 'we'll get back to you' pile."
        """,
        expected_output="3 investor-style roast lines",
        agent=investor_roaster_agent
    )
    tasks.append(investor_task)
    
    # Developer Roaster Task
    dev_task = Task(
        description=f"""
        Create 3 tech/developer culture roast lines based on this analysis:
        
        {context}
        
        Requirements:
        - Use tech references (GitHub, Stack Overflow, hackathons)
        - Include developer humor and sarcasm
        - Reference common tech clichés
        - Sound like an experienced dev
        - Use programming/tech analogies
        
        Examples:
        "This project sounds like something built at 3AM during a hackathon and never opened again."
        "This README has more lies than my LinkedIn profile."
        """,
        expected_output="3 developer-style roast lines",
        agent=dev_roaster_agent
    )
    tasks.append(dev_task)
    
    # Desi Roaster Task
    desi_task = Task(
        description=f"""
        Create 3 desi/Indian context roast lines based on this analysis:
        
        {context}
        
        Requirements:
        - Use Indian cultural references
        - Include desi humor and family jokes
        - Reference placement season, relatives, jugaad
        - Use Hindi/English mix where appropriate
        - Make it relatable for Indian audience
        
        Examples:
        "This resume has the same energy as 'beta kuch bhi likh de, HR thodi check karega.'"
        "This idea sounds like what your uncle suggests after 3 drinks at a family wedding."
        """,
        expected_output="3 desi-style roast lines",
        agent=desi_roaster_agent
    )
    tasks.append(desi_task)
    
    return tasks

def create_judge_task(roast_lines: List[str]) -> Task:
    return Task(
        description=f"""
        You are the head roast judge. Evaluate these roast lines and select the best ones:
        
        ROAST LINES:
        {chr(10).join(f"{i+1}. {line}" for i, line in enumerate(roast_lines))}
        
        Your job:
        1. Score each line for viral potential (0-10)
        2. Score harshness (0-10, 10=too harsh)
        3. Score accuracy (0-10)
        4. Select top 3-5 lines
        5. Calculate overall roast score (0-10)
        
        Consider:
        - Is it funny or just mean?
        - Is it shareable?
        - Is it accurate?
        - Will people want to post this?
        
        Return:
        - Selected roast lines with scores
        - Overall roast score
        - Viral potential rating
        """,
        expected_output="Selected roast lines with scores and overall rating",
        agent=judge_agent
    )

def create_composer_task(analysis: Dict[str, Any], judged_roasts: Dict[str, Any]) -> Task:
    return Task(
        description=f"""
        Create the final structured roast response:
        
        ANALYSIS: {analysis}
        SELECTED ROASTS: {judged_roasts}
        
        Create final output with:
        1. 🔥 Overall score (0-10)
        2. 💀 Best roast lines
        3. 🧠 Reality check (3-4 bullet points)
        4. 🚀 Glow-up plan (3-4 actionable fixes)
        
        Format:
        - Use emojis for visual appeal
        - Keep it concise and scannable
        - Make it shareable
        - Add viral hook at top
        
        Example format:
        🔥 ROAST SCORE: 3.1/10 💀
        
        "Best roast line here..."
        
        🧠 REALITY CHECK:
        • Issue 1
        • Issue 2
        
        🚀 GLOW-UP PLAN:
        • Fix 1
        • Fix 2
        """,
        expected_output="Final structured roast response with score, roasts, and action plan",
        agent=composer_agent
    )

# 🚀 MAIN ROAST ENGINE

class RoastEngine:
    """Main multi-agent roast system"""
    
    def __init__(self):
        self.crew = None
        
    def roast(self, text: str, roast_level: str = "medium") -> Dict[str, Any]:
        """
        Main roast pipeline
        roast_level: light, medium, savage, unhinged
        """
        
        # Step 1: Analyze content
        analyzer_task = create_analyzer_task(text)
        
        # Step 2: Generate roasts (parallel)
        # We'll run this after getting analysis
        analysis_result = {"mock": "analysis"}  # Placeholder
        
        # Step 3: Judge roasts
        # Step 4: Compose final response
        
        # For now, return mock structure
        return {
            "score": 3.1,
            "roast_lines": ["Mock roast line"],
            "reality_check": ["Mock reality check"],
            "glow_up_plan": ["Mock improvement"],
            "viral_rating": 0.7
        }
    
    def create_crew(self, tasks: List[Task]) -> Crew:
        """Create CrewAI crew with agents"""
        agents = [
            analyzer_agent,
            meme_roaster_agent, 
            investor_roaster_agent,
            dev_roaster_agent,
            desi_roaster_agent,
            judge_agent,
            composer_agent
        ]
        
        return Crew(
            agents=agents,
            tasks=tasks,
            verbose=2,
            process="hierarchical",  # Agents work in sequence
            memory=True  # Enable memory for context
        )
