"""
🔥 Roast Engine - Multi-Agent System
Built for viral, funny, and actually useful feedback
"""

from crewai import Agent, Task, Crew
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Sequence, Tuple
import openai
import os
import json
import re
from dotenv import load_dotenv

load_dotenv()

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def _parse_json_blob(raw: str) -> Any:
    """Best-effort JSON parse when the model wraps output in fences or prose."""
    text = (raw or "").strip()
    if not text:
        raise ValueError("Empty model response")
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()
    return json.loads(text)


def _chat_json(system: str, user: str, temperature: float = 0.5) -> Any:
    resp = openai.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=temperature,
        response_format={"type": "json_object"},
    )
    return _parse_json_blob(resp.choices[0].message.content or "")


def roast_level_instructions(level: str) -> str:
    return {
        "light": "Keep it playful and gentle — tease, don't wound. PG humor only.",
        "medium": "Witty and sharp, but still fair. No slurs, no harassment.",
        "savage": "Cut deep on the *content* (vague claims, clichés), not identity. Harsh but clever.",
        "unhinged": "Maximum chaos energy on the writing/idea itself — absurd metaphors, still no hate/slurs.",
    }.get(level, "Witty and sharp, but still fair.")


def compute_quality_score(analysis: Dict[str, Any]) -> float:
    """
    Weighted submission quality (higher = stronger content). 0–10 scale.
    clarity*0.3 + uniqueness*0.4 + execution*0.3
    """
    c = float(analysis.get("clarity_score") or 0)
    u = float(analysis.get("uniqueness_score") or 0)
    e = float(analysis.get("execution_score") or 0)
    return round(c * 0.3 + u * 0.4 + e * 0.3, 2)


def run_analysis(text: str) -> Dict[str, Any]:
    system = "You return only valid JSON matching the user schema. No markdown."
    user = f"""
Analyze this submission. Return JSON with keys:
- content_type: string (resume | startup_idea | linkedin | other)
- key_points: array of 3-5 strings
- tone: string
- clarity_score: number 0-10 (how clear is the message)
- uniqueness_score: number 0-10 (how original vs generic)
- execution_score: number 0-10 (specifics, proof, traction — not just vibes)
- issues: array of 3-6 short problem labels

TEXT:
{text}
"""
    data = _chat_json(system, user, temperature=0.25)
    if not isinstance(data, dict):
        raise ValueError("Analyzer returned non-object JSON")
    return data


def _lines_from_roast_payload(data: Any) -> List[str]:
    if isinstance(data, list):
        return [str(x).strip() for x in data if str(x).strip()]
    if isinstance(data, dict):
        for key in ("lines", "roast_lines", "roasts"):
            if key in data and isinstance(data[key], list):
                return [str(x).strip() for x in data[key] if str(x).strip()]
    raise ValueError("Roaster JSON must be a list or object with lines/roast_lines/roasts")


def run_style_roasts(
    analysis: Dict[str, Any],
    style: str,
    roast_level: str,
    count: int = 3,
) -> List[Dict[str, Any]]:
    ctx = json.dumps(
        {
            "content_type": analysis.get("content_type"),
            "key_points": analysis.get("key_points", []),
            "tone": analysis.get("tone"),
            "issues": analysis.get("issues", []),
            "clarity_score": analysis.get("clarity_score"),
            "uniqueness_score": analysis.get("uniqueness_score"),
            "execution_score": analysis.get("execution_score"),
        },
        ensure_ascii=False,
    )
    level = roast_level_instructions(roast_level)

    if style == "meme":
        system = "You write ONLY viral meme-style punchlines. No business advice. No tech stack talk. JSON only."
        user = f"""
{level}

You are a witty internet comedian: Indian meme culture, LinkedIn cringe, startup humor, one-liners, screenshot-worthy.

Rules:
- ONLY funny lines + cultural/meme references (IPL, Netflix, WhatsApp forwards, etc.)
- Do NOT sound like an investor or engineer
- Exactly {count} strings, each one sentence

Context JSON:
{ctx}

Return JSON: {{"roast_lines": ["line1", "line2", ...]}}
"""
    elif style == "investor":
        system = "You write ONLY investor / Shark Tank style roasts. No memes. No dev jargon. JSON only."
        user = f"""
{level}

You are a seasoned VC: unit economics, market, moat, traction, cliché pitches.

Rules:
- ONLY business critique and deal language (\"I'm out\", cap table, TAM, etc.)
- Do NOT use meme references or programming jokes
- Exactly {count} strings, each one sentence

Context JSON:
{ctx}

Return JSON: {{"roast_lines": ["line1", "line2", ...]}}
"""
    elif style == "dev":
        system = "You write ONLY developer / tech sarcasm. No VC pitch talk. No meme-page voice. JSON only."
        user = f"""
{level}

You are a senior engineer: hackathon graveyards, ChatGPT slop, resume-driven development, Jira, Stack Overflow.

Rules:
- ONLY technical sarcasm and engineering culture references
- Do NOT give fundraising feedback or generic meme jokes
- Exactly {count} strings, each one sentence

Context JSON:
{ctx}

Return JSON: {{"roast_lines": ["line1", "line2", ...]}}
"""
    elif style == "desi":
        system = "You write ONLY desi / Indian context humor. JSON only."
        user = f"""
{level}

You are brutally honest desi energy: family, placements, relatives, jugaad, Hinglish allowed.

Rules:
- ONLY culturally Indian angles
- Not generic Western meme templates unless very common in India
- Exactly {count} strings, each one sentence

Context JSON:
{ctx}

Return JSON: {{"roast_lines": ["line1", "line2", ...]}}
"""
    else:
        raise ValueError(f"Unknown style {style}")

    raw = _chat_json(system, user, temperature=0.85)
    lines = _lines_from_roast_payload(raw)
    out: List[Dict[str, Any]] = []
    for line in lines[:count]:
        out.append({"text": line, "style": style})
    return out


def run_judge(candidates: Sequence[Dict[str, Any]], roast_level: str) -> Dict[str, Any]:
    level = roast_level_instructions(roast_level)
    system = "You are the head judge at a comedy roast. You pick share-worthy lines and drop boring ones. JSON only."
    user = f"""
{level}

Candidates (each has text + style):
{json.dumps(list(candidates), ensure_ascii=False)}

Tasks:
1) Remove flat, generic, or purely mean-without-wit lines.
2) Pick the TOP 2 or 3 punchlines maximum (never more than 3).
3) Score each chosen line 0-10 for punch/viral wit (not harshness alone).

Return JSON:
{{
  "selected": [ {{ "text": "...", "style": "...", "punch_score": 8.2 }} ],
  "viral_rating": 0.0-1.0,
  "notes": "one short string"
}}
"""
    return _chat_json(system, user, temperature=0.35)


def run_composer(
    analysis: Dict[str, Any],
    selected: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    system = "You package feedback for sharing. JSON only."
    user = f"""
Analysis JSON:
{json.dumps(analysis, ensure_ascii=False)}

Winning roast lines:
{json.dumps(list(selected), ensure_ascii=False)}

Return JSON:
{{
  "reality_check": [ "3-4 short bullets about what's weak in the submission" ],
  "glow_up_plan": [ "3-4 actionable fixes" ]
}}
"""
    return _chat_json(system, user, temperature=0.4)

class AnalysisResult(BaseModel):
    """Structured output from analyzer agent"""
    content_type: str  # resume, idea, linkedin
    key_points: List[str]
    tone: str
    clarity_score: float
    uniqueness_score: float
    execution_score: float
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
        6. execution_score: 0-10 (specifics, proof, traction — not vibes alone)
        7. issues: list of main problems (generic, vague, no numbers, etc.)
        
        Return as JSON.
        """
        
        response = openai.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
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
    goal="ONLY funny meme-culture punchlines and references — zero business or tech critique",
    backstory="You ONLY speak in viral meme voice: Indian internet, LinkedIn cringe, relatable one-liners. You never pretend to be a VC or an engineer. If it isn't screenshot-worthy, you delete it.",
    verbose=True,
    allow_delegation=False
)

investor_roaster_agent = Agent(
    role="Investor Roaster", 
    goal="ONLY business / pitch critique — no memes, no code jokes",
    backstory="You ONLY channel Shark Tank / VC brain: markets, traction, moats, clichés. You never drop meme-page humor or GitHub shade — that's not your lane.",
    verbose=True,
    allow_delegation=False
)

dev_roaster_agent = Agent(
    role="Developer Roaster",
    goal="ONLY technical sarcasm and engineering-culture roasts",
    backstory="You ONLY roast like a senior dev: hackathons, Stack Overflow, AI slop, jargon resumes. You never pitch-startup-speak and you never run pure meme-page bits.",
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
    goal="Kill boring lines; pick 2–3 share-worthy punchlines; score wit and viral potential",
    backstory="You're the head judge: you cut generic insults, keep lines that are clever and postable, and you never return a wall of mediocrity.",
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
    - Execution Score: {analysis.get('execution_score', 0)}/10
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
        4. Drop boring/generic lines entirely
        5. Select at most TOP 3 lines (2-3 preferred)
        6. Overall quality score for the *submission* (0-10) uses clarity*0.3 + uniqueness*0.4 + execution*0.3 from analysis when available
        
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

def _styles_for_request(roast_style: Optional[str]) -> List[str]:
    s = (roast_style or "all").strip().lower()
    all_styles = ["meme", "investor", "dev", "desi"]
    if s in ("", "all", "any"):
        return all_styles
    if s in all_styles:
        return [s]
    return all_styles


def _normalize_judge_output(
    judged: Dict[str, Any],
    candidates: Sequence[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], float]:
    viral = judged.get("viral_rating")
    try:
        viral_f = float(viral) if viral is not None else 0.65
    except (TypeError, ValueError):
        viral_f = 0.65
    viral_f = max(0.0, min(1.0, viral_f))

    raw_sel = judged.get("selected")
    picked: List[Dict[str, Any]] = []
    if isinstance(raw_sel, list):
        for item in raw_sel:
            if not isinstance(item, dict):
                continue
            t = (item.get("text") or "").strip()
            if not t:
                continue
            picked.append(
                {
                    "text": t,
                    "style": str(item.get("style") or ""),
                    "punch_score": item.get("punch_score"),
                }
            )

    picked = picked[:3]
    if not picked and candidates:
        for c in candidates[:3]:
            picked.append(
                {"text": c["text"], "style": c.get("style", ""), "punch_score": None}
            )

    return picked, viral_f


class RoastEngine:
    """Main multi-agent roast system"""
    
    def __init__(self):
        self.crew = None
        
    def roast(
        self,
        text: str,
        roast_level: str = "medium",
        roast_style: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Main roast pipeline (OpenAI JSON stages: analyze → personas → judge → compose).
        roast_level: light, medium, savage, unhinged
        roast_style: meme | investor | dev | desi | all
        """
        analysis = run_analysis(text)
        styles = _styles_for_request(roast_style)

        candidates: List[Dict[str, Any]] = []
        per_style = 4 if len(styles) == 1 else 3
        for style in styles:
            candidates.extend(
                run_style_roasts(analysis, style, roast_level, count=per_style)
            )

        judged = run_judge(candidates, roast_level)
        selected, viral_rating = _normalize_judge_output(judged, candidates)

        composed = run_composer(analysis, selected)
        reality = composed.get("reality_check") if isinstance(composed, dict) else None
        glow = composed.get("glow_up_plan") if isinstance(composed, dict) else None
        if not isinstance(reality, list):
            reality = ["Tighten specifics — numbers, users, or proof beat adjectives."]
        if not isinstance(glow, list):
            glow = ["Rewrite one paragraph with a single sharp claim + one metric."]

        score = compute_quality_score(analysis)
        roast_lines = [x["text"] for x in selected]

        return {
            "score": score,
            "roast_lines": roast_lines,
            "reality_check": [str(x) for x in reality][:6],
            "glow_up_plan": [str(x) for x in glow][:6],
            "viral_rating": viral_rating,
            "content_type": str(analysis.get("content_type") or "unknown"),
            "analysis": analysis,
            "judge_notes": judged.get("notes") if isinstance(judged, dict) else None,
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
