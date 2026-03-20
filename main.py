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
import base64
from io import BytesIO
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFont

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


def _render_share_card_png(
    score: float,
    roast_lines: List[str],
    glow_up_plan: List[str],
    width: int = 1080,
    height: int = 1350,
) -> bytes:
    """Simple branded PNG for social sharing (no headless browser required)."""
    bg = (24, 16, 46)
    accent = (239, 68, 68)
    text_light = (243, 244, 246)
    muted = (156, 163, 175)
    img = Image.new("RGB", (width, height), color=bg)
    draw = ImageDraw.Draw(img)
    try:
        font_title = ImageFont.truetype("arial.ttf", 56)
        font_body = ImageFont.truetype("arial.ttf", 34)
        font_small = ImageFont.truetype("arial.ttf", 28)
    except OSError:
        font_title = ImageFont.load_default()
        font_body = ImageFont.load_default()
        font_small = ImageFont.load_default()

    y = 72
    draw.text((64, y), "Roast Engine", fill=text_light, font=font_title)
    y += 80
    draw.text((64, y), f"Roast score: {score:.1f}/10", fill=accent, font=font_title)
    y += 100

    quote = roast_lines[0] if roast_lines else "No roast line — try again."
    wrapped = []
    max_chars = 38
    words = quote.split()
    line = ""
    for w in words:
        test = (line + " " + w).strip()
        if len(test) > max_chars and line:
            wrapped.append(line)
            line = w
        else:
            line = test
    if line:
        wrapped.append(line)
    for ln in wrapped[:5]:
        draw.text((64, y), f'"{ln}"', fill=text_light, font=font_body)
        y += 48
    y += 24

    draw.text((64, y), "Fix:", fill=muted, font=font_small)
    y += 40
    for fix in (glow_up_plan or [])[:3]:
        draw.text((64, y), f"→ {fix[:80]}", fill=text_light, font=font_small)
        y += 36

    draw.text((64, height - 72), "roast-engine.app", fill=muted, font=font_small)
    buf = BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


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
        
        if request.roast_style is not None:
            s = str(request.roast_style).strip().lower()
            if s and s not in ("meme", "investor", "dev", "desi", "all"):
                raise HTTPException(
                    400,
                    "Invalid roast_style. Use: meme, investor, dev, desi, or all",
                )

        # Process through multi-agent system
        result = roast_engine.roast(
            text=request.text,
            roast_level=request.roast_level,
            roast_style=request.roast_style,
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
        rr = request.roast_response
        png = _render_share_card_png(
            score=rr.score,
            roast_lines=rr.roast_lines,
            glow_up_plan=rr.glow_up_plan,
        )
        b64 = base64.b64encode(png).decode("ascii")
        best = rr.roast_lines[0] if rr.roast_lines else ""
        share_text = f"💀 Roast Score: {rr.score:.1f}/10\n\n"{best}""
        return {
            "success": True,
            "format": "png",
            "image_base64": b64,
            "share_text": share_text,
            "viral_potential": "high" if rr.viral_rating > 0.7 else "medium",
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
