def get_dashboard_data(data):
    
    data.setdefault("internal_and_external_links", {}).update(
        {
            "Sales Order": "sales_order"
        }
    )
    
    transactions = data.setdefault("transactions", [])
    reference_section = next(
        (row for row in transactions if row.get("label") == "Reference"), None
    )

    if reference_section is None:
        reference_section = {"label": "Reference", "items": []}
        transactions.append(reference_section)

    reference_section["items"].append("Sales Order")

    return data