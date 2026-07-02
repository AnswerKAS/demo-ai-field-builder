"""Агент на LangChain + локальной Ollama (qwen3:4b-instruct), который заполняет
шаблон заявки тикет-системы, используя набор tools вместо ручного маппинга.

Работает в две фазы:
1. Сбор данных: модель с bind_tools в цикле вызывает нужные инструменты,
   получая значения для полей заявки из "внешних систем" (см. mock_backend.py).
2. Финализация: модель с with_structured_output(method="json_schema") на основе
   истории диалога (включая результаты всех вызовов инструментов) собирает
   валидный список полей строго по pydantic-схеме Field. Этот способ вместо
   вызова отдельного "финального" tool выбран потому, что Ollama пока не
   поддерживает принудительный tool_choice — а вот JSON-schema-constrained
   generation (параметр format у Ollama) поддерживается и работает надежно
   даже на маленьких моделях.
"""

import json
import os

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_ollama import ChatOllama

from schemas import FilledFields
from tools import ALL_TOOLS

OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:4b-instruct")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
MAX_STEPS = 8

TOOLS_BY_NAME = {t.name: t for t in ALL_TOOLS}

SYSTEM_PROMPT = """Ты — агент, который заполняет JSON-шаблон заявки для тикет-системы.
Тебе дан шаблон заявки (name, fields) и контекст запроса (login, email, issue_text).
Для КАЖДОГО поля из fields нужно получить значение через соответствующий инструмент.

Никогда не придумывай значения сам и не подставляй их напрямую — только результатами
вызовов инструментов. Правила выбора инструмента по id поля:

Если инструмент для необязательного поля (visible="optional") вернул null — оставь
value равным null, не выдумывай замену. Как только у тебя есть данные для всех полей,
прекрати вызывать инструменты и ответь текстом, что данные собраны."""

FINALIZE_PROMPT = """Собери финальный список полей заявки. Используй значения,
полученные из вызовов инструментов выше (не придумывай новые). Верни ВСЕ поля
исходного шаблона строго в том же порядке, что и в шаблоне, с теми же id, name,
type, visible, options и catalog_id — заполни только value."""


def _log(verbose: bool, message: str) -> None:
    if verbose:
        print(message)


def fill_ticket_fields(template: dict, context: dict, verbose: bool = True) -> dict:
    """Прогоняет шаблон заявки через агента и возвращает заявку с заполненными value."""

    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL, temperature=0)
    llm_with_tools = llm.bind_tools(ALL_TOOLS)
    llm_finalizer = llm.with_structured_output(FilledFields, method="json_schema")

    user_prompt = (
        "Контекст запроса:\n"
        f"{json.dumps(context, ensure_ascii=False, indent=2)}\n\n"
        "Шаблон заявки для заполнения:\n"
        f"{json.dumps(template, ensure_ascii=False, indent=2)}"
    )

    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_prompt)]

    for step in range(1, MAX_STEPS + 1):
        ai_message = llm_with_tools.invoke(messages)
        messages.append(ai_message)

        if not ai_message.tool_calls:
            _log(verbose, f"[шаг {step}] модель считает сбор данных завершенным: {ai_message.content!r}")
            break

        for call in ai_message.tool_calls:
            _log(verbose, f"[шаг {step}] вызов инструмента: {call['name']}({call['args']})")

            tool_fn = TOOLS_BY_NAME.get(call["name"])
            if tool_fn is None:
                result = f"Ошибка: неизвестный инструмент {call['name']}"
            else:
                try:
                    result = tool_fn.invoke(call["args"])
                except Exception as exc:  # заглушка отвечает ошибкой, агент решает, что делать дальше
                    result = f"Ошибка при вызове инструмента: {exc}"

            _log(verbose, f"[шаг {step}] результат: {result}")
            messages.append(
                ToolMessage(content=json.dumps(result, ensure_ascii=False, default=str), tool_call_id=call["id"])
            )
    else:
        _log(verbose, f"Достигнут лимит в {MAX_STEPS} шагов сбора данных, перехожу к финализации.")

    _log(verbose, "Финализация: собираю итоговый JSON через structured output...")
    messages.append(HumanMessage(content=FINALIZE_PROMPT))
    filled: FilledFields = llm_finalizer.invoke(messages)

    return {**template, "fields": [f.model_dump() for f in filled.fields]}
