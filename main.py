import json

from agent import fill_ticket_fields

TICKET_TEMPLATE = {
    "name": "ИТ-поддержка Совкомбанк",
    "fields": [
        {
            "id": 4,
            "name": "Категория запроса",
            "type": "catalog",
            "value": None,
            "visible": "required",
            "options": None,
            "catalog_id": 2407,
        },
        {
            "id": 5,
            "name": "Тип запроса",
            "type": "catalog",
            "value": None,
            "visible": "required",
            "options": None,
            "catalog_id": 1910,
        },
        {
            "id": 540,
            "name": "Описание",
            "type": "text",
            "value": None,
            "visible": "required",
            "options": None,
            "catalog_id": None,
        },
        {
            "id": 921,
            "name": "Заявка по сотруднику (ФИО)",
            "type": "person",
            "value": "-2",
            "visible": "required",
            "options": None,
            "catalog_id": None,
        },
        {
            "id": 646,
            "name": "Выберите Ваш адрес из списка",
            "type": "catalog",
            "value": None,
            "visible": "optional",
            "options": None,
            "catalog_id": 1370,
        },
        {
            "id": 648,
            "name": "Выберите Ваш адрес из списка",
            "type": "catalog",
            "value": None,
            "visible": "optional",
            "options": None,
            "catalog_id": 2954,
        },
        {
            "id": 3,
            "name": "Дирекция",
            "type": "catalog",
            "value": None,
            "visible": "optional",
            "options": None,
            "catalog_id": 2213,
        },
        {
            "id": 652,
            "name": "Имя компьютера",
            "type": "text",
            "value": None,
            "visible": "required",
            "options": None,
            "catalog_id": None,
        },
    ],
}

REQUEST_CONTEXT = {
    "login": "ivanov_ii",
    "email": "ivanov_ii@sovcombank.ru",
    "issue_text": "Не работает принтер на 3 этаже, срочно нужна замена картриджа",
}


def main():
    result = fill_ticket_fields(TICKET_TEMPLATE, REQUEST_CONTEXT, verbose=True)
    print("\nИтоговая заявка:")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
