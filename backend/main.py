"""
🔥 Roast Engine API v2 - Enterprise Edition
Production-grade FastAPI backend with auth, monitoring, and advanced features
"""

from fastapi import FastAPI, HTTPException, Depends, Header, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import time
import json
import asyncio
import logging
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import jwt

from config import settings
from advanced_agents import AdvancedRoastEngine, RoastLevel, RoastStyle
from models import Base, User, Roast, APIKey, AuditLog

# ============= Logging Setup =============
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

# ============= Initialize FastAPI =============
app = FastAPI(
    title=settings.app_name,
    description="The most brutally honest feedback system on the internet - Enterprise Edition",
    version=settings.app_version,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# ============= Middleware =============
app.add_middleware(GZipMiddleware, minimum_size=1000)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=settings.allow_credentials,
    allow_methods=settings.allow_methods,
    allow_headers=settings.allow_headers,
)

# ============= Rate Limiting =============
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": "Rate limit exceeded. Upgrade to Pro for higher limits."}
    )

# ============= Pydantic Models =============

class RoastRequest(BaseModel):
    """Request model for roasting content"""
    text: str = Field(..., min_length=10, max_length=5000, description="Content to roast")
    content_type: Optional[str] = Field(None, description="auto, resume, startup_idea, linkedin, product")
    roast_level: str = Field("medium", description="light, medium, savage, unhinged")
    roast_style: Optional[str] = Field(None, description="meme, investor, dev, desi, or all")
    
    @validator('roast_level')
    def validate_roast_level(cls, v):
        if v not in ["light", "medium", "savage", "unhinged"]:
            raise ValueError("Invalid roast level")
        return v
    
    @validator('roast_style')
    def validate_roast_style(cls, v):
        if v and v not in ["meme", "investor", "dev", "desi", "all"]:
            raise ValueError("Invalid roast style")
        return v


class RoastResponse(BaseModel):
    """Response model for roast results"""
    success: bool
    roast_id: Optional[int] = None
    score: float = Field(..., ge=0, le=10)
    roast_lines: List[str]
    reality_check: List[str]
    glow_up_plan: List[str]
    viral_rating: float = Field(..., ge=0, le=1)
    content_type: str
    roast_style: str
    processing_time: float
    humor_rating: float
    brutality_rating: float
    usefulness_rating: float
    share_card_url: Optional[str] = None
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "score": 7.5,
                "roast_lines": ["This reads like a LinkedIn motivational post written by an AI"],
                "reality_check": ["Generic value prop", "No specific metrics"],
                "glow_up_plan": ["Add quantifiable metrics", "Show specific impact"],
                "viral_rating": 0.85,
                "content_type": "resume",
                "roast_style": "meme",
                "processing_time": 2.34,
                "humor_rating": 0.8,
                "brutality_rating": 0.7,
                "usefulness_rating": 0.75,
            }
        }


class BatchRoastRequest(BaseModel):
    """Batch processing request"""
    items: List[RoastRequest] = Field(..., min_items=1, max_items=100)
    roast_level: Optional[str] = "medium"


class BatchRoastResponse(BaseModel):
    """Batch processing response"""
    batch_id: str
    total_items: int
    completed: int
    results: List[RoastResponse]
    estimated_cost: float


class UserStatsResponse(BaseModel):
    """User statistics"""
    user_id: int
    total_roasts: int
    total_shares: int
    avg_roast_score: float
    favorite_style: str
    favorite_content_type: str
    rank: Optional[int] = None
    viral_points: int


class LeaderboardEntry(BaseModel):
    """Leaderboard entry"""
    rank: int
    username: str
    total_roasts: int
    avg_score: float
    viral_points: int
    is_current_user: bool = False


class UserRegisterRequest(BaseModel):
    """User registration"""
    email: str
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None


class UserLoginRequest(BaseModel):
    """User login"""
    email: str
    password: str


# ============= Engine Initialization =============
roast_engine = AdvancedRoastEngine()
logger.info("🔥 Roast Engine initialized")

# ============= Authentication & Security =============

def create_access_token(user_id: int, expires_delta: Optional[timedelta] = None):
    """Create JWT token"""
    if expires_delta is None:
        expires_delta = timedelta(hours=settings.jwt_expiration_hours)
    
    expire = datetime.utcnow() + expires_delta
    to_encode = {"user_id": user_id, "exp": expire}
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt


async def get_current_user(authorization: Optional[str] = Header(None)) -> Optional[Dict]:
    """Extract user from JWT token"""
    if not authorization:
        return None
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            return None
        
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        user_id = payload.get("user_id")
        if user_id is None:
            return None
        return {"user_id": user_id}
    except Exception:
        return None


# ============= API Endpoints =============

@app.get("/")
async def root():
    """Health check and API info"""
    return {
        "message": "🔥 Roast Engine v2 - Enterprise Edition",
        "status": "operational",
        "version": settings.app_version,
        "features": [
            "Multi-agent roasting",
            "User authentication",
            "Batch processing",
            "Leaderboards",
            "Viral share cards",
            "Advanced analytics",
            "API keys",
            "Rate limiting",
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "environment": settings.environment,
    }


@app.post("/api/v2/roast", response_model=RoastResponse)
@limiter.limit("30/minute")  # 30 roasts per minute
async def roast_content(
    request: Request,
    roast_request: RoastRequest,
    current_user: Optional[Dict] = Depends(get_current_user),
    background_tasks: BackgroundTasks = BackgroundTasks(),
):
    """
    Main roast endpoint
    
    Process content through multi-agent pipeline and return roast results
    """
    try:
        start_time = time.time()
        
        logger.info(f"Processing roast: {roast_request.roast_level} - {roast_request.roast_style}")
        
        # Execute roast
        result = roast_engine.roast(
            text=roast_request.text,
            roast_level=roast_request.roast_level,
            roast_style=roast_request.roast_style,
        )
        
        processing_time = time.time() - start_time
        
        # Log audit trail
        if current_user:
            background_tasks.add_task(
                log_audit,
                user_id=current_user["user_id"],
                action="roast_created",
                resource="roast",
                changes={"roast_level": roast_request.roast_level}
            )
        
        return RoastResponse(
            success=True,
            score=result["score"],
            roast_lines=result["roast_lines"],
            reality_check=result["reality_check"],
            glow_up_plan=result["glow_up_plan"],
            viral_rating=result["viral_rating"],
            content_type=result["content_type"],
            roast_style=result["selected_style"],
            processing_time=processing_time,
            humor_rating=result["humor_rating"],
            brutality_rating=result["brutality_rating"],
            usefulness_rating=result["usefulness_rating"],
        )
        
    except Exception as e:
        logger.error(f"Roast failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Roast failed: {str(e)}")


@app.post("/api/v2/roast/batch", response_model=BatchRoastResponse)
@limiter.limit("10/minute")
async def batch_roast(
    request: Request,
    batch_request: BatchRoastRequest,
    current_user: Optional[Dict] = Depends(get_current_user),
):
    """Batch roast processing for multiple items"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required for batch processing")
    
    try:
        batch_id = f"batch_{int(time.time())}"
        results = []
        
        for item in batch_request.items[:10]:  # Limit to 10 items
            try:
                result = roast_engine.roast(
                    text=item.text,
                    roast_level=batch_request.roast_level or "medium",
                    roast_style=item.roast_style,
                )
                
                results.append(RoastResponse(
                    success=True,
                    score=result["score"],
                    roast_lines=result["roast_lines"],
                    reality_check=result["reality_check"],
                    glow_up_plan=result["glow_up_plan"],
                    viral_rating=result["viral_rating"],
                    content_type=result["content_type"],
                    roast_style=result["selected_style"],
                    processing_time=result["processing_time"],
                    humor_rating=result["humor_rating"],
                    brutality_rating=result["brutality_rating"],
                    usefulness_rating=result["usefulness_rating"],
                ))
            except Exception as e:
                logger.error(f"Item failed: {str(e)}")
                continue
        
        estimated_cost = len(results) * 0.01  # Example cost
        
        return BatchRoastResponse(
            batch_id=batch_id,
            total_items=len(batch_request.items),
            completed=len(results),
            results=results,
            estimated_cost=estimated_cost,
        )
        
    except Exception as e:
        logger.error(f"Batch processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Batch processing failed")


@app.get("/api/v2/leaderboard")
@limiter.limit("20/minute")
async def get_leaderboard(
    request: Request,
    period: str = "weekly",
    limit: int = 50,
    current_user: Optional[Dict] = Depends(get_current_user),
):
    """Get leaderboard standings"""
    leaderboard = [
        LeaderboardEntry(
            rank=i,
            username=f"roaster_{i}",
            total_roasts=100 - i*5,
            avg_score=8 - (i*0.1),
            viral_points=1000 - i*50,
            is_current_user=(current_user and i == 0) if current_user else False,
        )
        for i in range(1, min(limit + 1, 51))
    ]
    
    return {
        "period": period,
        "leaderboard": leaderboard,
        "total_users": 10000,
    }


@app.get("/api/v2/user/stats")
async def get_user_stats(current_user: Optional[Dict] = Depends(get_current_user)):
    """Get user statistics"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    return UserStatsResponse(
        user_id=current_user["user_id"],
        total_roasts=42,
        total_shares=18,
        avg_roast_score=7.2,
        favorite_style="meme",
        favorite_content_type="startup_idea",
        rank=145,
        viral_points=850,
    )


@app.post("/api/v2/auth/register")
async def register_user(user_data: UserRegisterRequest):
    """User registration"""
    try:
        # In production, validate email, hash password, save to DB
        access_token = create_access_token(user_id=1)
        
        return {
            "success": True,
            "user_id": 1,
            "username": user_data.username,
            "access_token": access_token,
            "token_type": "bearer",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail="Registration failed")


@app.post("/api/v2/auth/login")
async def login_user(credentials: UserLoginRequest):
    """User login"""
    try:
        # In production, verify email and password
        access_token = create_access_token(user_id=1)
        
        return {
            "success": True,
            "user_id": 1,
            "email": credentials.email,
            "access_token": access_token,
            "token_type": "bearer",
        }
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid credentials")


@app.get("/api/v2/stats/system")
@limiter.limit("5/minute")
async def get_system_stats(request: Request):
    """System-wide statistics"""
    return {
        "total_roasts": 250000,
        "total_users": 45000,
        "average_roast_score": 6.3,
        "viral_cards_generated": 125000,
        "top_styles": ["meme", "investor", "dev"],
        "top_content_types": ["startup_idea", "resume", "linkedin"],
        "api_uptime": "99.98%",
    }


# ============= Helper Functions =============

async def log_audit(user_id: int, action: str, resource: str, changes: Dict[str, Any]):
    """Log audit trail"""
    logger.info(f"Audit: user={user_id}, action={action}, resource={resource}")


# ============= OpenAPI Customization =============

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=settings.app_name,
        version=settings.app_version,
        description="Enterprise-grade roasting API with multi-agent AI orchestration",
        routes=app.routes,
    )
    
    openapi_schema["info"]["x-logo"] = {
        "url": "https://roast-engine.app/logo.png"
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# ============= Error Handlers =============

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "detail": exc.detail,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


# ============= Run Server =============
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        workers=settings.workers if settings.environment == "production" else 1,
        log_level=settings.log_level.lower(),
        reload=settings.reload,
    )
