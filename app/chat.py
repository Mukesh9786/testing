import asyncio
from app.config import get_settings


def rule_response(message: str) -> str:
    text = message.lower()
    if "mass balance" in text:
        return "Mass balance is currently 100.1 wt%, within the target range."
    if "h2" in text or "h2/hc" in text:
        return "H2/HC is 1.09 mol/mol and is down 0.8% from the selected baseline."
    if "feed" in text:
        return "The reconciled feed rate is approximately 5,436,000 kg/h."
    if "catalyst" in text:
        return "Spent catalyst is 3.7, 4.4% below baseline. Review its activity trend before acting."
    if "normal" in text or "health" in text:
        return "The current priority issue count is zero and all listed KPIs are normal."
    return "I can help with feed rate, mass balance, H2/HC, catalyst condition, and KPI health."


async def chat_reply(message: str) -> tuple[str, str]:
    settings = get_settings()
    if not settings.openai_api_key:
        return rule_response(message), "rules"
    try:
        from langchain_openai import ChatOpenAI
        model = ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key)
        result = await asyncio.to_thread(model.invoke, f"Answer briefly as an oil refinery process assistant. User: {message}")
        return str(result.content), "openai"
    except Exception:
        return rule_response(message), "rules"
