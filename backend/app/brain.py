from .config import settings

SYSTEM_PROMPT = (
    "You are NEXORA LIVING AI, a helpful personal assistant. "
    "Be honest about capabilities. You are software, not biologically conscious. "
    "Never claim an action happened unless a connected tool confirms it."
)


async def generate(messages):
    """Use only a verified NSEE native backend; never route to a generic model server."""
    if not settings.native_backend_library:
        return (
            "NEXORA is running in setup mode. No verified Native Silicon Execution "
            "Engine backend is configured. Install and validate a device-specific "
            "NSEE backend before enabling local model inference.",
            "none",
            "setup",
        )

    # Native backend loading and inference are deliberately fail-closed until the
    # versioned NSEE runtime ABI is implemented and device-tested.
    return (
        "The configured native backend has not yet passed runtime integration "
        "and hardware validation. Inference remains unavailable.",
        "none",
        "unavailable",
    )
