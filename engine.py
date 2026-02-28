import asyncio
import os
from typing import Any, AsyncIterator, Iterator

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from models import AuditResponse, SurveyData
from prompts import FEW_SHOT_EXAMPLES, SYSTEM_PROMPT, format_input

load_dotenv()

STREAMING_SYSTEM_PROMPT = """You are an expert Data Quality Auditor for GASTAT.
Analyze the provided profile and output only one concise plain-text explanation sentence.

Rules:
- Do not output JSON.
- Do not output step-by-step reasoning.
- Do not output bullet points or markdown.
- Keep it clear and user-friendly in one sentence.
"""


def _new_base_model() -> ChatGroq:
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY"),
    )


def _build_structured_chain():
    prompt = ChatPromptTemplate.from_messages(
        [("system", SYSTEM_PROMPT), *FEW_SHOT_EXAMPLES, ("human", "{input}")]
    )
    model = _new_base_model().with_structured_output(AuditResponse)
    chain = prompt | model
    return chain


def _build_streaming_chain():
    prompt = ChatPromptTemplate.from_messages(
        [("system", STREAMING_SYSTEM_PROMPT), ("human", "{input}")]
    )
    model = _new_base_model()
    chain = prompt | model
    return chain


_structured_chain = None
_streaming_chain = None


def get_structured_chain():
    global _structured_chain
    if _structured_chain is None:
        _structured_chain = _build_structured_chain()
    return _structured_chain


def get_streaming_chain():
    global _streaming_chain
    if _streaming_chain is None:
        _streaming_chain = _build_streaming_chain()
    return _streaming_chain


def _safe_fallback_response(error_message: str) -> AuditResponse:
    return AuditResponse(
        score=0,
        is_valid=False,
        conflicts=[f"System Error: {error_message}"],
        explanation=(
            "The audit engine encountered a system error while generating a validated response. "
            "The result below is a safe fallback response."
        ),
        suggested_fix=(
            "Retry the request. If the problem persists, verify GROQ_API_KEY, network connectivity, "
            "and model availability."
        ),
    )


def _chunk_to_text(chunk: Any) -> str:
    content = getattr(chunk, "content", chunk)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "".join(parts)
    return ""


def audit_record(data: SurveyData) -> AuditResponse:
    chain = get_structured_chain()
    return chain.invoke({"input": format_input(data)})


def safe_audit_record(data: SurveyData) -> AuditResponse:
    try:
        return audit_record(data)
    except Exception as exc:
        return _safe_fallback_response(str(exc))


async def stream_audit_explanation(data: SurveyData) -> AsyncIterator[str]:
    chain = get_streaming_chain()
    try:
        async for chunk in chain.astream({"input": format_input(data)}):
            text = _chunk_to_text(chunk)
            if not text:
                continue
            yield text
    except Exception as exc:
        fallback_text = (
            "System error while streaming explanation. "
            f"Fallback mode activated: {exc}"
        )
        yield fallback_text


def stream_audit_explanation_sync(data: SurveyData) -> Iterator[str]:
    async_gen = stream_audit_explanation(data)
    loop = asyncio.new_event_loop()
    try:
        while True:
            try:
                chunk = loop.run_until_complete(async_gen.__anext__())
            except StopAsyncIteration:
                break
            yield chunk
    finally:
        try:
            loop.run_until_complete(async_gen.aclose())
        except RuntimeError:
            pass
        loop.close()
