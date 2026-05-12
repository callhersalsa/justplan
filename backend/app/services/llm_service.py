from openai import AzureOpenAI
from typing import Any, Dict, List, Optional
from app.config import get_settings
from app.utils import prompts

settings = get_settings()

client = AzureOpenAI(
    api_key=settings.AZURE_OPENAI_API_KEY,
    api_version=settings.AZURE_OPENAI_API_VERSION,
    azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
)


def initialize_client():
    """Reinitialize client if needed (sync safe)."""
    global client
    client = AzureOpenAI(
        api_key=settings.AZURE_OPENAI_API_KEY,
        api_version=settings.AZURE_OPENAI_API_VERSION,
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
    )


def complete(
    system_prompt: str,
    user_prompt: str,
    json_mode: bool = True,
    temperature: float = 0.1,
) -> str:

    kwargs = {
        "model": settings.AZURE_OPENAI_CHAT_DEPLOYMENT,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message.content


async def embed(text: str) -> list[float]:
    """
    Convert text → vector embedding (1536 dim)
    """

    if not text:
        return [0.0] * 1536

    response = client.embeddings.create(
        model=settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
        input=text
    )

    return response.data[0].embedding

def extract_changes(chunk: str, matched_tasks: List[Dict], source_type: str) -> Dict[str, Any]:
    prompt = prompts.EXTRACT_CHANGES.format(
        chunk=chunk,
        matched_tasks=matched_tasks,
        source_type=source_type,
    )
    return complete(prompts.SYSTEM_EXTRACTION, prompt, json_mode=True)


def generate_clarification_question(ambiguous_chunk: str, task_context: str, people_candidates: List[Dict]) -> str:
    prompt = prompts.CLARIFICATION_QUESTION.format(
        ambiguous_chunk=ambiguous_chunk,
        task_context=task_context,
        people_candidates=people_candidates,
    )
    return complete(prompts.SYSTEM_CLARIFICATION, prompt, json_mode=False)


def generate_change_justification(task_id: str, diffs: List[Dict], source_evidence: str) -> Dict[str, Any]:
    prompt = prompts.CHANGE_JUSTIFICATION.format(
        task_id=task_id,
        diffs=diffs,
        evidence=source_evidence,
    )
    return complete(prompts.SYSTEM_CHANGE_JUSTIFICATION, prompt, json_mode=True)


def generate_risk_reason(
    task: Dict,
    overdue_days: int,
    downstream_count: int,
    comms_signals: List[str],
) -> str:

    prompt = prompts.RISK_REASON.format(
        task=task,
        overdue_days=overdue_days,
        downstream_count=downstream_count,
        comms_signals=comms_signals,
    )
    return complete(prompts.SYSTEM_RISK_REASON, prompt, json_mode=False)


def answer_query(question: str, rag_context: str, project_context: str) -> str:
    prompt = prompts.ANSWER_QUERY.format(
        question=question,
        rag_context=rag_context,
        project_context=project_context,
    )
    return complete(prompts.SYSTEM_CHATBOT, prompt, json_mode=False)


def generate_project_insight(
    project_id: str,
    health_score: int,
    top_risks: List[Dict],
    recent_changes: List[Dict],
) -> str:

    prompt = prompts.PROJECT_INSIGHT.format(
        project_id=project_id,
        health_score=health_score,
        top_risks=top_risks,
        recent_changes=recent_changes,
    )
    return complete(prompts.SYSTEM_PROJECT_INSIGHT, prompt, json_mode=False)



