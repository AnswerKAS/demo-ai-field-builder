"""LangChain tools, которые агент использует для заполнения полей заявки."""

from typing import Optional

from langchain_core.tools import tool

from mock_backend import (
    CATALOGS,
    FG_TO_ADDRESS,
    ORACLE_SERVICE_MAP,
    PYRUS_USERS,
    SKVOZNYAK_DB,
)


@tool
def get_catalog_values(catalog_id: int) -> list[dict]:
    """Вернуть список значений справочника Pyrus (psb.st_pyrus_parent_services)
    по catalog_id в виде [{"id": ..., "name": ...}, ...]."""
    return CATALOGS.get(catalog_id, [])


@tool
def get_service_type_id(query: str) -> Optional[dict]:
    """Найти в справочнике "Тип запроса" (catalog_id=1910) элемент, максимально
    соответствующий текстовому описанию проблемы пользователя, сходить по его id
    в Oracle и вернуть {"id": id справочника, "name": ..., "item_id": id в Oracle}."""
    query_words = set(query.lower().split())
    best_item = None
    best_score = -1
    for item in CATALOGS.get(1910, []):
        name_lower = item["name"].lower()
        score = len(set(name_lower.split()) & query_words)
        if name_lower in query.lower():
            score += 10
        if score > best_score:
            best_score = score
            best_item = item
    if best_item is None or best_score <= 0:
        return None
    return {
        "id": best_item["id"],
        "name": best_item["name"],
        "item_id": ORACLE_SERVICE_MAP.get(best_item["id"]),
    }


@tool
def create_description(context: str) -> str:
    """Сформировать текст поля "Описание" заявки на основе обращения пользователя."""
    text = context.strip()
    if not text:
        return text
    text = text[0].upper() + text[1:]
    if not text.endswith((".", "!", "?")):
        text += "."
    return text


@tool
def get_pyrus_person_id(email: str) -> Optional[str]:
    """Сходить в БД пользователей Pyrus и по email вернуть внутренний ID пользователя
    Pyrus. Используется для полей с type="person"."""
    return PYRUS_USERS.get(email)


@tool
def get_addres(login: str, catalog_id: int) -> Optional[int]:
    """Сходить в БД сотрудников ("сквозняк") по login, получить FG сотрудника,
    проверить в ES, что для этого FG есть адрес в справочнике catalog_id,
    и вернуть item_id найденного адреса (или null, если не найден)."""
    employee = SKVOZNYAK_DB.get(login)
    if not employee:
        return None
    return FG_TO_ADDRESS.get((employee["fg"], catalog_id))


@tool
def get_direction(login: str) -> Optional[int]:
    """Сходить в БД сотрудников ("сквозняк") по login и вернуть item_id дирекции."""
    employee = SKVOZNYAK_DB.get(login)
    return employee["direction_id"] if employee else None


@tool
def get_computer_name(login: str) -> Optional[str]:
    """Сходить в БД сотрудников ("сквозняк") по login и вернуть имя закрепленного ПК."""
    employee = SKVOZNYAK_DB.get(login)
    return employee["computer_name"] if employee else None


ALL_TOOLS = [
    get_catalog_values,
    get_service_type_id,
    create_description,
    get_pyrus_person_id,
    get_addres,
    get_direction,
    get_computer_name,
]
