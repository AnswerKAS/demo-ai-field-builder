"""Pydantic-схемы шаблона заявки тикет-системы."""

from typing import Any, List, Optional, Union

from pydantic import BaseModel


class Field(BaseModel):
    id: int
    name: str
    type: str
    value: Optional[Any] = None
    visible: str
    options: Optional[Any] = None
    catalog_id: Optional[int] = None


class TicketTemplate(BaseModel):
    name: str
    fields: List[Field]


class FilledField(BaseModel):
    """Поле заявки в финальном ответе агента.

    В отличие от Field, value описан конкретным union (а не Any) и обязателен
    (без default) — это дает Ollama однозначную JSON-схему для constrained
    decoding. С Any/default=None модель на структурированном выводе постоянно
    возвращала value=null, даже имея нужные данные из tool-вызовов.
    """

    id: int
    name: str
    type: str
    value: Union[str, int, None]
    visible: str
    options: Optional[Any] = None
    catalog_id: Optional[int] = None


class FilledFields(BaseModel):
    """Финальный структурированный ответ агента: список полей заявки с value."""

    fields: List[FilledField]
