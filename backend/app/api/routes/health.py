from fastapi import APIRouter
from app.core.config import settings
from app.schemas.health import HealthResponse

router = APIRouter(prefix="/health", tags=["Health"])

@router.get("", response_model=HealthResponse)
async def get_health():
    supabase_configured = (
        bool(settings.SUPABASE_URL) 
        and "placeholder" not in settings.SUPABASE_URL
        and bool(settings.SUPABASE_ANON_KEY)
        and "placeholder" not in settings.SUPABASE_ANON_KEY
    )
    gemini_configured = (
        bool(settings.GEMINI_API_KEY) 
        and "placeholder" not in settings.GEMINI_API_KEY
    )

    return HealthResponse(
        status="healthy",
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        services={
            "api": "online",
            "supabase": "connected" if supabase_configured else "needs_configuration",
            "gemini": "configured" if gemini_configured else "needs_configuration"
        }
    )
