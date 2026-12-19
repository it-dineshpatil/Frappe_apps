def get_dashboard_data(data):
    
    data.setdefault("internal_and_external_links", {}).update(
        {
            "Gate Pass InOut": "custom_reference_document"
        }
    )
    
    transactions = data.setdefault("transactions", [])
    reference_section = next(
        (row for row in transactions if row.get("label") == "Connections"), None
    )

    if reference_section is None:
        reference_section = {"label": "Connections", "items": []}
        transactions.append(reference_section)

    reference_section["items"].append("Gate Pass InOut")

    return data