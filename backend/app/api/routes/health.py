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

    supabase_status = "needs_configuration"
    if supabase_configured:
        try:
            import httpx
            response = httpx.get(
            f"{settings.SUPABASE_URL.rstrip('/')}/rest/v1/",
                headers={
                    "apikey": settings.SUPABASE_ANON_KEY,
                },
                timeout=5,
            )
            supabase_status = (
                "connected"
                if response.is_success
                else f"error_{response.status_code}"
        )
        except Exception as e:
            supabase_status = f"error_{type(e).__name__}"

    return HealthResponse(
        status="healthy",
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        services={
            "api": "online",
            "supabase": supabase_status,
            "gemini": "configured" if gemini_configured else "needs_configuration"
        }
    )
