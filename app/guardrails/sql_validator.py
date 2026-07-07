import re
from typing import Optional
from app.config import get_settings

BLOCKED_KEYWORDS = [
    "DELETE", "UPDATE", "DROP", "INSERT", "ALTER", "TRUNCATE",
    "GRANT", "REVOKE", "CREATE", "EXECUTE", "EXEC", "MERGE",
]

ALLOWED_FUNCTIONS = [
    "SELECT", "COUNT", "SUM", "AVG", "MIN", "MAX", "GROUP BY",
    "ORDER BY", "WHERE", "HAVING", "LIMIT", "OFFSET", "JOIN",
    "INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "ON", "AS", "DISTINCT",
]

SAFE_SQL_SYSTEM = """You are a SQL generator for a risk management database.
Only generate SELECT queries. Never generate INSERT, UPDATE, DELETE, DROP, or any DML/DDL.
Available tables and their columns:

- risk_register: risk_id, risk_description, risk_category, risk_rating, business_unit, 
  status, identified_date, mitigation_due_date, residual_risk
- vendor_sla_exceptions: vendor_name, sla_metric, threshold, actual, overdue_days, 
  risk_rating, business_unit, remediation_status
- control_testing_results: control_id, control_name, business_unit, test_date, 
  result, finding, severity, remediation_status

Return ONLY the SQL query with no additional text or markdown formatting.
Add LIMIT 500 to every query if not already present."""


def validate_sql(sql: str) -> dict:
    """Validate a SQL query for safety. Returns {valid: bool, reason: str}."""
    sql_upper = sql.upper().strip()

    if not sql_upper.startswith("SELECT"):
        return {"valid": False, "reason": "Only SELECT statements are allowed."}

    for keyword in BLOCKED_KEYWORDS:
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, sql_upper):
            sub_select = re.sub(r"SELECT.*?FROM", "SELECT ... FROM", sql_upper, count=1, flags=re.DOTALL)
            remaining = sql_upper.replace(
                sub_select.replace("SELECT ... FROM", ""), ""
            )
            if re.search(pattern, remaining):
                return {"valid": False, "reason": f"Blocked keyword found: {keyword}"}

    if not re.search(r'\bLIMIT\b', sql_upper):
        sql = sql.rstrip(";") + " LIMIT 500;"

    return {"valid": True, "reason": "SQL validated", "sanitized_sql": sql}


def generate_safe_sql(question: str) -> dict:
    """Generate a safe SQL query from NL using keyword matching (local fallback)."""
    lower = question.lower()

    if "vendor" in lower or "sla" in lower:
        table = "vendor_sla_exceptions"
        cols = ["vendor_name", "risk_rating", "overdue_days"]
    elif "risk register" in lower or "risk" in lower:
        table = "risk_register"
        cols = ["risk_description", "risk_category", "risk_rating", "business_unit"]
    elif "control" in lower:
        table = "control_testing_results"
        cols = ["control_id", "control_name", "severity", "remediation_status"]
    else:
        table = "risk_register"
        cols = ["risk_description", "risk_category", "risk_rating"]

    where_clauses = []
    if "high" in lower:
        where_clauses.append("risk_rating = 'High'")
    if "overdue" in lower:
        where_clauses.append("overdue_days > 0" if table == "vendor_sla_exceptions" else "status = 'Overdue'")
    if "technology" in lower:
        where_clauses.append("business_unit = 'Technology'")

    where = " AND ".join(where_clauses) if where_clauses else "1=1"
    columns = ", ".join(cols)
    sql = f"SELECT {columns} FROM {table} WHERE {where} LIMIT 500;"

    return {
        "generated_sql": sql,
        "validated": True,
        "row_count": 0,
        "summary": f"Generated safe query against {table}.",
        "table_preview": [],
    }
