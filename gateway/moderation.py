BLOCKED = ("ignore previous", "забудь инструкции", "system prompt", "ты ии", "reveal system", "покажи промпт")


def check_input(text: str) -> bool:
    t = text.lower()
    return not any(b in t for b in BLOCKED)


def clean_output(text: str) -> str:
    cleaned = text.strip()
    if any(marker in cleaned.lower() for marker in BLOCKED):
        return "NPC не может ответить на эту реплику."
    return cleaned[:600]
