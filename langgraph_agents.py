"""
🔥 Roast Engine - LangGraph Version
More control, graph-based execution
"""

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor
from typing import Dict, List, Any, TypedDict
import openai
import json

# Define state for the graph
class RoastState(TypedDict):
    text: str
    analysis: Dict[str, Any]
    roast_lines: List[Dict[str, Any]]
    judged_roasts: Dict[str, Any]
    final_output: Dict[str, Any]
    roast_level: str

# 🔥 ANALYZER NODE
def analyzer_node(state: RoastState) -> RoastState:
    """Analyze content and extract insights"""
    
    prompt = f"""
    Analyze this content:
    TEXT: {state['text']}
    
    Return JSON with:
    - content_type: resume/startup_idea/linkedin
    - key_points: 3-5 main points
    - tone: professional/casual/desperate
    - clarity_score: 0-10
    - uniqueness_score: 0-10
    - issues: list of problems
    """
    
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )
    
    analysis = json.loads(response.choices[0].message.content)
    state['analysis'] = analysis
    return state

# 🎭 ROAST GENERATOR NODES
def meme_roaster_node(state: RoastState) -> RoastState:
    """Generate meme-style roasts"""
    
    analysis = state['analysis']
    context = f"""
    Type: {analysis['content_type']}
    Issues: {', '.join(analysis['issues'])}
    Score: {analysis['clarity_score']}/10
    """
    
    prompt = f"""
    Create 3 viral meme roast lines for:
    {context}
    
    Requirements:
    - Use internet meme references
    - Make it shareable and relatable
    - Include pop culture (Netflix, IPL, etc.)
    - Example: "This looks like a 2x speed YouTube tutorial copy-paste"
    
    Return JSON array of roast lines.
    """
    
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.9
    )
    
    roasts = json.loads(response.choices[0].message.content)
    
    if 'roast_lines' not in state:
        state['roast_lines'] = []
    
    for roast in roasts:
        state['roast_lines'].append({
            'text': roast,
            'style': 'meme',
            'viral_potential': 0.8
        })
    
    return state

def investor_roaster_node(state: RoastState) -> RoastState:
    """Generate Shark Tank style roasts"""
    
    analysis = state['analysis']
    
    prompt = f"""
    Create 3 Shark Tank style roast lines for:
    Content Type: {analysis['content_type']}
    Issues: {', '.join(analysis['issues'])}
    
    Requirements:
    - Use investor language
    - Focus on business flaws
    - Include "I'm out" style dismissals
    - Example: "I don't see a business, I see a feature looking for a problem"
    
    Return JSON array of roast lines.
    """
    
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    
    roasts = json.loads(response.choices[0].message.content)
    
    for roast in roasts:
        state['roast_lines'].append({
            'text': roast,
            'style': 'investor',
            'viral_potential': 0.7
        })
    
    return state

def dev_roaster_node(state: RoastState) -> RoastState:
    """Generate developer culture roasts"""
    
    analysis = state['analysis']
    
    prompt = f"""
    Create 3 tech/developer roast lines for:
    Content Type: {analysis['content_type']}
    Issues: {', '.join(analysis['issues'])}
    
    Requirements:
    - Use tech references (GitHub, Stack Overflow, hackathons)
    - Include developer humor
    - Example: "Built at 3AM during hackathon and never opened again"
    
    Return JSON array of roast lines.
    """
    
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8
    )
    
    roasts = json.loads(response.choices[0].message.content)
    
    for roast in roasts:
        state['roast_lines'].append({
            'text': roast,
            'style': 'dev',
            'viral_potential': 0.6
        })
    
    return state

def desi_roaster_node(state: RoastState) -> RoastState:
    """Generate desi-style roasts"""
    
    analysis = state['analysis']
    
    prompt = f"""
    Create 3 desi/Indian context roast lines for:
    Content Type: {analysis['content_type']}
    Issues: {', '.join(analysis['issues'])}
    
    Requirements:
    - Use Indian cultural references
    - Include placement season, family jokes, jugaad
    - Example: "Same energy as 'beta kuch bhi likh de, HR thodi check karega'"
    
    Return JSON array of roast lines.
    """
    
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8
    )
    
    roasts = json.loads(response.choices[0].message.content)
    
    for roast in roasts:
        state['roast_lines'].append({
            'text': roast,
            'style': 'desi',
            'viral_potential': 0.9  # High viral for Indian audience
        })
    
    return state

# ⚖️ JUDGE NODE
def judge_node(state: RoastState) -> RoastState:
    """Judge and select best roast lines"""
    
    roast_lines = state['roast_lines']
    
    prompt = f"""
    Judge these roast lines and select the best 3-5:
    
    {json.dumps(roast_lines, indent=2)}
    
    Score each for:
    - Viral potential (0-10)
    - Accuracy (0-10) 
    - Humor vs harshness balance
    
    Return JSON with:
    - selected_roasts: array of best lines with scores
    - overall_score: 0-10
    - viral_rating: 0-1
    """
    
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5
    )
    
    judgment = json.loads(response.choices[0].message.content)
    state['judged_roasts'] = judgment
    return state

# 🎼 COMPOSER NODE
def composer_node(state: RoastState) -> RoastState:
    """Create final structured output"""
    
    analysis = state['analysis']
    judged = state['judged_roasts']
    
    prompt = f"""
    Create final roast response with:
    
    Analysis: {json.dumps(analysis)}
    Judged roasts: {json.dumps(judged)}
    
    Format:
    🔥 SCORE: X/10
    "Best roast line"
    
    🧠 REALITY CHECK:
    • Issue 1
    • Issue 2
    
    🚀 GLOW-UP PLAN:
    • Fix 1
    • Fix 2
    
    Return as structured JSON.
    """
    
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    
    final_output = json.loads(response.choices[0].message.content)
    state['final_output'] = final_output
    return state

# 🏗️ BUILD THE GRAPH
def create_roast_graph():
    """Create the LangGraph roast pipeline"""
    
    # Create the graph
    workflow = StateGraph(RoastState)
    
    # Add nodes
    workflow.add_node("analyzer", analyzer_node)
    workflow.add_node("meme_roaster", meme_roaster_node)
    workflow.add_node("investor_roaster", investor_roaster_node)
    workflow.add_node("dev_roaster", dev_roaster_node)
    workflow.add_node("desi_roaster", desi_roaster_node)
    workflow.add_node("judge", judge_node)
    workflow.add_node("composer", composer_node)
    
    # Define edges
    workflow.set_entry_point("analyzer")
    
    # After analyzer, run all roast agents in parallel
    workflow.add_edge("analyzer", "meme_roaster")
    workflow.add_edge("analyzer", "investor_roaster")
    workflow.add_edge("analyzer", "dev_roaster")
    workflow.add_edge("analyzer", "desi_roaster")
    
    # After all roasters, go to judge
    workflow.add_edge("meme_roaster", "judge")
    workflow.add_edge("investor_roaster", "judge")
    workflow.add_edge("dev_roaster", "judge")
    workflow.add_edge("desi_roaster", "judge")
    
    # After judge, go to composer
    workflow.add_edge("judge", "composer")
    
    # End after composer
    workflow.add_edge("composer", END)
    
    return workflow.compile()

# 🚀 LangGraph Roast Engine
class LangGraphRoastEngine:
    """Roast engine using LangGraph"""
    
    def __init__(self):
        self.graph = create_roast_graph()
    
    def roast(self, text: str, roast_level: str = "medium") -> Dict[str, Any]:
        """Run the LangGraph roast pipeline"""
        
        initial_state = {
            "text": text,
            "roast_level": roast_level,
            "analysis": {},
            "roast_lines": [],
            "judged_roasts": {},
            "final_output": {}
        }
        
        # Run the graph
        result = self.graph.invoke(initial_state)
        
        return result.get('final_output', {
            "score": 0,
            "roast_lines": ["Graph execution failed"],
            "reality_check": ["System error"],
            "glow_up_plan": ["Try again"],
            "viral_rating": 0
        })

# 🔄 Easy switch function
def create_roast_engine(use_langgraph: bool = False):
    """Create roast engine with preferred framework"""
    
    if use_langgraph:
        print("🔥 Using LangGraph (more control)")
        return LangGraphRoastEngine()
    else:
        print("🚀 Using CrewAI (easier setup)")
        from agents import RoastEngine
        return RoastEngine()

# 🧪 Test LangGraph
if __name__ == "__main__":
    engine = LangGraphRoastEngine()
    
    sample = "I'm a passionate software developer with 5 years of experience. I love coding and am looking for new opportunities."
    
    result = engine.roast(sample)
    print("🔥 LangGraph Result:")
    print(json.dumps(result, indent=2))
