"""
🔥 Roast Engine - Main API Server
FastAPI backend for the viral roast agent system
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import uvicorn
import os
from dotenv import load_dotenv

from agents import RoastEngine

load_dotenv()

app = FastAPI(
    title="Roast Engine API",
    description="The most brutally honest feedback tool on the internet",
    version="1.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, limit this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 📝 Pydantic Models
class RoastRequest(BaseModel):
    text: str = Field(..., min_length=10, description="Text to roast (resume, idea, LinkedIn, etc.)")
    content_type: Optional[str] = Field(None, description="auto or resume/idea/linkedin")
    roast_level: str = Field("medium", description="light, medium, savage, unhinged")
    roast_style: Optional[str] = Field(None, description="meme, investor, dev, desi, or all")

class RoastResponse(BaseModel):
    success: bool
    score: float
    roast_lines: List[str]
    reality_check: List[str]
    glow_up_plan: List[str]
    viral_rating: float
    content_type: str
    processing_time: float

class ShareCardRequest(BaseModel):
    roast_response: RoastResponse
    format: str = "image"  # image or text

# 🚀 Initialize Roast Engine
roast_engine = RoastEngine()

# 📊 Health Check
@app.get("/")
async def root():
    return {
        "message": "🔥 Roast Engine is LIVE",
        "status": "ready to roast",
        "agents": ["analyzer", "meme_roaster", "investor_roaster", "dev_roaster", "desi_roaster", "judge", "composer"]
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "ready": True}

# 🔥 Main Roast Endpoint
@app.post("/roast", response_model=RoastResponse)
async def roast_content(request: RoastRequest):
    """
    Main roast endpoint - processes content through multi-agent pipeline
    """
    try:
        import time
        start_time = time.time()
        
        # Validate roast level
        valid_levels = ["light", "medium", "savage", "unhinged"]
        if request.roast_level not in valid_levels:
            raise HTTPException(400, f"Invalid roast level. Use: {', '.join(valid_levels)}")
        
        # Process through multi-agent system
        result = roast_engine.roast(
            text=request.text,
            roast_level=request.roast_level
        )
        
        processing_time = time.time() - start_time
        
        return RoastResponse(
            success=True,
            score=result.get("score", 0),
            roast_lines=result.get("roast_lines", []),
            reality_check=result.get("reality_check", []),
            glow_up_plan=result.get("glow_up_plan", []),
            viral_rating=result.get("viral_rating", 0),
            content_type=result.get("content_type", "unknown"),
            processing_time=processing_time
        )
        
    except Exception as e:
        raise HTTPException(500, f"Roast failed: {str(e)}")

# 🎨 Generate Share Card
@app.post("/share-card")
async def generate_share_card(request: ShareCardRequest):
    """
    Generate shareable image card for viral distribution
    """
    try:
        # This will generate an image with the roast content
        # For now, return mock response
        
        return {
            "success": True,
            "card_url": "https://roast-engine.in/card/abc123",
            "share_text": f"💀 Roast Score: {request.roast_response.score}/10",
            "viral_potential": "high" if request.roast_response.viral_rating > 0.7 else "medium"
        }
        
    except Exception as e:
        raise HTTPException(500, f"Card generation failed: {str(e)}")

# 📈 Get Roast Stats
@app.get("/stats")
async def get_stats():
    """
    Get system statistics (for monitoring)
    """
    return {
        "total_roasts": 0,  # Would track in real DB
        "average_score": 4.2,
        "popular_styles": ["meme", "investor"],
        "viral_cards_generated": 0,
        "top_content_types": ["resume", "startup_idea"]
    }

# 🧪 Test Endpoints
@app.post("/test-roast")
async def test_roast():
    """
    Quick test with sample content
    """
    sample_text = """
    I'm a passionate software developer with 5 years of experience. 
    I love coding and am looking for new opportunities. 
    Skills: Python, JavaScript, React. 
    I'm a hard worker and quick learner.
    """
    
    request = RoastRequest(
        text=sample_text,
        roast_level="medium"
    )
    
    return await roast_content(request)

# 🚀 Run Server
if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port, reload=True)
