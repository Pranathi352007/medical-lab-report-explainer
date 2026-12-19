def filter_report(report_context, plan):
    parameters = {p.lower() for p in plan.get("parameters", [])}
    flag = plan.get("classification_filter", "none")
    if plan.get("scope") != "all" and not parameters:
        return []
    results = []
    for item in report_context:
        name = str(item.get("Standard_Name") or item.get("Parameter") or "").lower()
        classification = str(item.get("Classification") or "").lower()
        if parameters and name not in parameters:
            continue
        if flag == "abnormal" and classification not in ("low", "high"):
            continue
        if flag not in ("none", "abnormal") and classification != flag:
            continue
        results.append(item)
    return results
