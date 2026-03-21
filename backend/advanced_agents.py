"""
🔥 Advanced Multi-Agent System
Enhanced roast agents with memory, scoring, and style variations
"""

from typing import List, Dict, Any, Optional
import json
from enum import Enum
from dataclasses import dataclass
from datetime import datetime
import asyncio
from abc import ABC, abstractmethod


class RoastLevel(str, Enum):
    """Roast intensity levels"""
    LIGHT = "light"
    MEDIUM = "medium"
    SAVAGE = "savage"
    UNHINGED = "unhinged"


class RoastStyle(str, Enum):
    """Roast personality styles"""
    MEME = "meme"
    INVESTOR = "investor"
    DEV = "dev"
    DESI = "desi"
    ALL = "all"


@dataclass
class RoastAnalysis:
    """Structure for roast analysis"""
    content_type: str
    tone: str
    clarity: float  # 0-1
    originality: float  # 0-1
    actionability: float  # 0-1
    structure: str


@dataclass
class RoastResult:
    """Final roast output structure"""
    score: float  # 0-10
    roast_lines: List[str]
    reality_check: List[str]
    glow_up_plan: List[str]
    viral_rating: float  # 0-1
    content_type: str
    selected_style: str
    humor_rating: float
    brutality_rating: float
    usefulness_rating: float
    processing_time: float
    model_used: str
    tokens_used: int


class BaseAgent(ABC):
    """Abstract base agent"""

    def __init__(self, name: str, role: str, description: str):
        self.name = name
        self.role = role
        self.description = description
        self.memory = []

    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute agent task"""
        pass

    def add_memory(self, event: str):
        """Add to memory"""
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            "event": event
        })

    def get_memory(self) -> List[Dict]:
        """Retrieve memory (last 10)"""
        return self.memory[-10:]


class AnalyzerAgent(BaseAgent):
    """
    Content Analyzer Agent
    - Detects content type (resume, startup idea, LinkedIn, etc)
    - Analyzes tone, clarity, and structure
    - Sets baseline for other agents
    """

    def __init__(self):
        super().__init__(
            name="Analyzer",
            role="Content Analyst",
            description="Analyzes content structure and tone"
        )

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        text = input_data.get("text", "")
        
        # Content type detection (expanded)
        content_types = {
            "resume": ["experience", "skills", "education", "objective"],
            "startup_idea": ["problem", "solution", "market", "business model"],
            "linkedin": ["happy", "excited", "thrilled", "opportunity", "blessed"],
            "product": ["features", "benefits", "pricing", "product"],
            "code": ["def ", "function", "class ", "import", "const "],
        }
        
        detected_type = "auto"
        for ctype, keywords in content_types.items():
            if sum(1 for kw in keywords if kw.lower() in text.lower()) >= 2:
                detected_type = ctype
                break
        
        analysis = RoastAnalysis(
            content_type=detected_type,
            tone="professional" if len(text) > 500 else "casual",
            clarity=0.75,
            originality=0.6,
            actionability=0.7,
            structure="well-structured" if text.count(".") > 3 else "loose"
        )
        
        self.add_memory(f"Analyzed {detected_type} content")
        
        return {
            "analysis": analysis,
            "detected_type": detected_type,
            "text_length": len(text),
            "word_count": len(text.split()),
        }


class MemeRoasterAgent(BaseAgent):
    """
    Meme Roaster Agent
    - Viral, relatable humor
    - Meme references and internet culture
    - TikTok/Twitter style roasts
    """

    def __init__(self):
        super().__init__(
            name="Meme Roaster",
            role="Viral Humor Expert",
            description="Creates meme-style roasts with internet culture references"
        )

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        content_type = input_data.get("detected_type", "auto")
        roast_level = input_data.get("roast_level", "medium")
        
        # Meme roast templates
        meme_roasts = {
            "resume": [
                "This resume is giving 'LinkedIn influencer who only posts motivational quotes'",
                "Tried to count your achievements... I counted them. It was quick.",
                "This reads like it was written by an AI learning how to be human",
            ],
            "startup_idea": [
                "Idea: Y for X. Translation: 💀",
                "This startup idea is like that one bar after 10pm - nobody asked for it",
                "'Disruptive' = 'I didn't research the market'",
            ],
            "linkedin": [
                "Blessed? Grateful? Sir/Madam, you just got a job, not salvation",
                "LinkedIn post energy: Motivational poster + LinkedIn + desperation",
                "That caption screams 'I discovered professional development yesterday'",
            ]
        }
        
        roasts = meme_roasts.get(content_type, meme_roasts["startup_idea"])
        
        self.add_memory(f"Generated meme roasts for {roast_level} level")
        
        return {
            "style": "meme",
            "roast_lines": roasts[:3],
            "humor_score": 0.85,
            "virality_potential": 0.8,
        }


class InvestorRoasterAgent(BaseAgent):
    """
    Investor Roaster Agent
    - Shark Tank / VC style feedback
    - Business model critique
    - Market analysis
    """

    def __init__(self):
        super().__init__(
            name="Investor",
            role="Shark Tank Expert",
            description="Delivers investor-style brutal feedback"
        )

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        content_type = input_data.get("detected_type", "auto")
        
        investor_roasts = {
            "startup_idea": [
                "I see a feature looking for a problem. For that reason... I'm out.",
                "Your TAM is smaller than your ask. Next!",
                "Competitive advantage? Your PowerPoint is cleaner. That's it.",
            ],
            "resume": [
                "Your CV says 'passionate developer' - so does every GitHub user",
                "No measurable impact, no exit velocity. You're a feature, not a business.",
                "Where's your differentiation? Where's your moat?",
            ]
        }
        
        roasts = investor_roasts.get(content_type, [
            "Show me the unit economics",
            "What's your retention curve?",
            "Your metrics don't justify your ask",
        ])
        
        self.add_memory("Generated investor-style roasts")
        
        return {
            "style": "investor",
            "roast_lines": roasts[:3],
            "business_critique": ["No clear moat", "Market not validated", "Weak positioning"],
            "urgency_score": 0.7,
        }


class DevRoasterAgent(BaseAgent):
    """
    Developer Culture Roaster
    - Tech stack jokes
    - Code quality roasts
    - DevOps/Architecture humor
    """

    def __init__(self):
        super().__init__(
            name="Dev Roaster",
            role="Engineering Culture Expert",
            description="Roasts with developer culture and tech humor"
        )

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        dev_roasts = [
            "Code that 'works on my machine' is not a feature, it's a confession",
            "You probably use var instead of let and const. Shame.",
            "Your git history looks like a ransom note written in CAPS",
            "README.md: 'Just run npm install'. And then... prayers?",
            "Circular dependencies detected. In your personal goals.",
        ]
        
        self.add_memory("Generated dev culture roasts")
        
        return {
            "style": "dev",
            "roast_lines": dev_roasts[:3],
            "tech_culture_score": 0.75,
            "code_quality_critique": ["No tests", "Zero documentation", "Technical debt"],
        }


class DesiRoasterAgent(BaseAgent):
    """
    Desi/Indian Context Roaster
    - Hindi/Desi expressions
    - Indian tech culture humor
    - Regional context
    """

    def __init__(self):
        super().__init__(
            name="Desi Roaster",
            role="Desi Culture Expert",
            description="Roasts with Indian context and cultural references"
        )

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        desi_roasts = [
            "Uncle asking 'beta, job lag gayi?' after seeing your LinkedIn",
            "Mom: 'Yeh startup chal jaayega?' English translation: 'Will this pay rent?'",
            "Your resume is like a shaadi profile - overselling, under-delivering",
            "Startup idea is 'Uber for Dosa'. Sir, it's called a food court.",
            "'Passion' != 'Profit'. Your baap will tell you",
        ]
        
        self.add_memory("Generated desi culture roasts")
        
        return {
            "style": "desi",
            "roast_lines": desi_roasts[:3],
            "cultural_relevance": 0.9,
            "regional_humor": True,
        }


class JudgeAgent(BaseAgent):
    """
    Judge Agent
    - Scores roast quality
    - Selects best lines from all agents
    - Ensures balance of humor + usefulness
    """

    def __init__(self):
        super().__init__(
            name="Judge",
            role="Quality Evaluator",
            description="Scores and selects best roasts"
        )

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        agent_outputs = input_data.get("agent_outputs", {})
        roast_level = input_data.get("roast_level", "medium")
        
        # Aggregate roasts
        all_roasts = []
        for style, output in agent_outputs.items():
            roasts = output.get("roast_lines", [])
            all_roasts.extend(roasts)
        
        # Score calculation
        roast_count = len(all_roasts)
        score = min(10, 2 + roast_count + (4 if roast_count > 3 else 0))
        if roast_level == "savage":
            score = min(10, score + 1.5)
        elif roast_level == "light":
            score = max(1, score - 2)
        
        # Viral potential
        viral_rating = 0.6 if len(all_roasts) > 3 else 0.4
        
        self.add_memory(f"Judged {roast_count} roasts, score: {score}")
        
        return {
            "selected_roasts": all_roasts[:5],
            "score": score,
            "viral_rating": viral_rating,
            "quality_metrics": {
                "originality": 0.7,
                "humor": 0.75,
                "actionability": 0.65,
            }
        }


class ComposerAgent(BaseAgent):
    """
    Composer Agent
    - Structures final output
    - Creates reality check & glow-up plan
    - Formats for delivery
    """

    def __init__(self):
        super().__init__(
            name="Composer",
            role="Output Formatter",
            description="Composes final structured response"
        )

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        roast_lines = input_data.get("selected_roasts", [])
        score = input_data.get("score", 5.0)
        detected_type = input_data.get("detected_type", "auto")
        
        # Reality check templates
        reality_checks = {
            "resume": ["Generic value prop", "No metrics or proof", "Passive voice overuse"],
            "startup_idea": ["Untested market hypothesis", "No competitive moat", "Weak go-to-market"],
            "linkedin": ["Humble-brag energy", "Missing ask/call-to-action", "Overused hashtags"],
        }
        
        # Glow-up plan templates
        glow_up_plans = {
            "resume": [
                "Add quantifiable achievements (numbers > words)",
                "Show impact, not just tasks done",
                "Tailor to job description, stop generic spray",
            ],
            "startup_idea": [
                "Validate with 10+ customer interviews",
                "Define clear differentiation vs competitors",
                "Build MVP, not pitch deck",
            ],
            "linkedin": [
                "Share actual wins, not feelings",
                "Make it about audience, not about you",
                "Include CTA: what you're looking for",
            ]
        }
        
        reality = reality_checks.get(detected_type, ["Unclear messaging", "Lacks specificity"])
        glow_up = glow_up_plans.get(detected_type, ["Be more specific", "Add evidence", "Show impact"])
        
        self.add_memory("Composed final roast output")
        
        return {
            "roast_lines": roast_lines[:4],
            "reality_check": reality[:3],
            "glow_up_plan": glow_up[:3],
            "score": score,
            "content_type": detected_type,
        }


class AdvancedRoastEngine:
    """
    Advanced Roast Engine with multi-agent orchestration
    """

    def __init__(self):
        self.analyzer = AnalyzerAgent()
        self.meme_roaster = MemeRoasterAgent()
        self.investor_roaster = InvestorRoasterAgent()
        self.dev_roaster = DevRoasterAgent()
        self.desi_roaster = DesiRoasterAgent()
        self.judge = JudgeAgent()
        self.composer = ComposerAgent()

    async def roast_async(
        self,
        text: str,
        roast_level: str = "medium",
        roast_style: Optional[str] = None,
    ) -> RoastResult:
        """
        Execute multi-agent pipeline asynchronously
        """
        import time
        start_time = time.time()

        # Step 1: Analyzer
        analysis_output = await self.analyzer.execute({
            "text": text,
            "roast_level": roast_level,
        })

        # Step 2: Run selected roasters in parallel
        agents_to_run = []
        if roast_style == "all" or roast_style is None:
            agents_to_run = [
                self.meme_roaster,
                self.investor_roaster,
                self.dev_roaster,
                self.desi_roaster,
            ]
        else:
            style_map = {
                "meme": self.meme_roaster,
                "investor": self.investor_roaster,
                "dev": self.dev_roaster,
                "desi": self.desi_roaster,
            }
            if roast_style in style_map:
                agents_to_run = [style_map[roast_style]]

        roaster_tasks = [
            agent.execute({
                "text": text,
                "detected_type": analysis_output["detected_type"],
                "roast_level": roast_level,
            })
            for agent in agents_to_run
        ]

        roaster_outputs = await asyncio.gather(*roaster_tasks)
        agent_outputs = {
            agent.name: output
            for agent, output in zip(agents_to_run, roaster_outputs)
        }

        # Step 3: Judge
        judge_output = await self.judge.execute({
            "agent_outputs": agent_outputs,
            "roast_level": roast_level,
            "detected_type": analysis_output["detected_type"],
        })

        # Step 4: Composer
        composer_output = await self.composer.execute({
            "selected_roasts": judge_output["selected_roasts"],
            "score": judge_output["score"],
            "detected_type": analysis_output["detected_type"],
        })

        processing_time = time.time() - start_time

        return RoastResult(
            score=composer_output["score"],
            roast_lines=composer_output["roast_lines"],
            reality_check=composer_output["reality_check"],
            glow_up_plan=composer_output["glow_up_plan"],
            viral_rating=judge_output["viral_rating"],
            content_type=composer_output["content_type"],
            selected_style=roast_style or "all",
            humor_rating=0.75,
            brutality_rating=0.65,
            usefulness_rating=0.7,
            processing_time=processing_time,
            model_used="crew-ai-orchestrated",
            tokens_used=0,
        )

    def roast(
        self,
        text: str,
        roast_level: str = "medium",
        roast_style: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Synchronous wrapper for roast
        """
        import asyncio
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        result = loop.run_until_complete(
            self.roast_async(text, roast_level, roast_style)
        )

        return {
            "score": result.score,
            "roast_lines": result.roast_lines,
            "reality_check": result.reality_check,
            "glow_up_plan": result.glow_up_plan,
            "viral_rating": result.viral_rating,
            "content_type": result.content_type,
            "selected_style": result.selected_style,
            "processing_time": result.processing_time,
            "humor_rating": result.humor_rating,
            "brutality_rating": result.brutality_rating,
            "usefulness_rating": result.usefulness_rating,
        }
