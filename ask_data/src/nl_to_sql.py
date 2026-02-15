"""
NL→SQL module: tries Claude LLM first, falls back to smart rule-based engine.
Used by pages/03_Analytics_QA.py
"""
import sys, os, re, json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

# ── Helpers ───────────────────────────────────────────────────────────────────

def _schema_str(schema: dict) -> str:
    lines = []
    for table, cols in schema.items():
        if isinstance(cols, list) and cols and isinstance(cols[0], dict):
            col_strs = [f"{c['column_name']} ({c['column_type']})" for c in cols]
        else:
            col_strs = [str(c) for c in cols] if isinstance(cols, list) else []
        lines.append(f"Table: {table}\nColumns: {', '.join(col_strs)}")
    return "\n\n".join(lines)


def _column_names(schema: dict, table: str) -> list[str]:
    """Return list of column name strings for a table."""
    cols = schema.get(table, [])
    if isinstance(cols, list) and cols:
        if isinstance(cols[0], dict):
            return [c["column_name"] for c in cols]
        return [str(c) for c in cols]
    return []


# ── Rule-based engine ─────────────────────────────────────────────────────────

# Table keyword maps (order matters — more specific first)
_TABLE_KEYWORDS = [
    ("o2_gas_data_fclm",    ["o2", "oxygen", "o2 usage", "o2 data", "o2_gas"]),
    ("gas_mixing_system",   ["gas mix", "gas_mix", "mixing", "gas system", "gas_mixing"]),
    ("cure_table1",         ["cure", "machine", "failure", "machine type", "cure table"]),
]

def _pick_table(q: str, schema: dict) -> str:
    """Pick the most relevant table based on question keywords."""
    ql = q.lower()
    for table, kws in _TABLE_KEYWORDS:
        if table in schema and any(kw in ql for kw in kws):
            return table
    # Fallback: first table in schema
    if schema:
        return next(iter(schema))
    return "cure_table1"


def _find_column(cols: list[str], keywords: list[str]) -> str | None:
    """Return first column whose name contains any of the keywords (case-insensitive)."""
    for kw in keywords:
        for c in cols:
            if kw in c.lower():
                return c
    return None


def _rule_based_sql(question: str, schema: dict) -> dict:
    """
    Build a meaningful SQL query using keyword rules.
    Returns {"sql": ..., "rationale": ...}
    """
    q = question.strip()
    ql = q.lower()
    table = _pick_table(q, schema)
    cols = _column_names(schema, table)

    # ── Detect explicit table override ────────────────────────────────────────
    for t in schema:
        if t.lower() in ql:
            table = t
            cols = _column_names(schema, table)
            break

    # ── Detect aggregation intent ──────────────────────────────────────────────

    # COUNT / how many
    count_kws = ["count", "how many", "number of", "total count", "frequency"]
    # SUM / total
    sum_kws = ["sum", "total", "totals"]
    # AVERAGE / avg
    avg_kws = ["average", "avg", "mean"]
    # MAX
    max_kws = ["max", "maximum", "highest", "most"]
    # MIN
    min_kws = ["min", "minimum", "lowest", "least"]
    # TOP N / list
    top_match = re.search(r'\btop\s+(\d+)\b', ql)
    limit_match = re.search(r'\blimit\s+(\d+)\b', ql)

    # ── Detect GROUP BY candidate ─────────────────────────────────────────────
    group_kws_map = {
        "by machine":   ["machine", "machine_type", "machinetype"],
        "by month":     ["month", "yearmonth", "date_month"],
        "by date":      ["date", "timestamp", "created"],
        "by type":      ["type", "machine_type"],
        "by category":  ["category", "cat"],
        "grouped by":   [],   # will extract next word
    }

    group_col = None
    for phrase, candidates in group_kws_map.items():
        if phrase in ql:
            if phrase == "grouped by":
                # Extract the word after "grouped by"
                m = re.search(r'grouped by\s+(\w+)', ql)
                if m:
                    candidates = [m.group(1)]
            if candidates:
                group_col = _find_column(cols, candidates)
            break

    # Also look for "by <word>" pattern
    if not group_col:
        m = re.search(r'\bby\s+(\w+)', ql)
        if m:
            kw = m.group(1)
            group_col = _find_column(cols, [kw])

    # ── Detect numeric column ─────────────────────────────────────────────────
    numeric_kws_for_agg = []
    # Gather candidates from question words
    for word in re.findall(r'\w+', ql):
        numeric_kws_for_agg.append(word)

    num_col = _find_column(cols, ["failure", "flowrate", "flow", "o2_purity", "purity",
                                  "count", "value", "amount", "total", "usage",
                                  "pressure", "rate", "qty", "quantity",
                                  "volume", "weight", "score", "mix_ratio",
                                  "temperature", "humidity"])

    # ── Date/time column detection ────────────────────────────────────────────
    date_col = _find_column(cols, ["date", "time", "timestamp", "month", "year",
                                   "created", "updated", "recorded"])

    # ── Build SQL ─────────────────────────────────────────────────────────────

    # TOP N / LIMIT
    if top_match:
        n = int(top_match.group(1))
        sql = f"SELECT * FROM {table} LIMIT {n}"
        rationale = f"Returning the top {n} records from {table}."

    elif limit_match:
        n = int(limit_match.group(1))
        sql = f"SELECT * FROM {table} LIMIT {n}"
        rationale = f"Returning {n} records from {table}."

    # COUNT with GROUP BY
    elif any(k in ql for k in count_kws) and group_col:
        sql = f"SELECT {group_col}, COUNT(*) AS record_count FROM {table} GROUP BY {group_col} ORDER BY record_count DESC LIMIT 1000"
        rationale = f"Counting records in {table} grouped by {group_col}."

    # COUNT without GROUP BY
    elif any(k in ql for k in count_kws):
        if date_col and any(k in ql for k in ["month", "day", "year", "date", "daily", "monthly"]):
            sql = f"SELECT {date_col}, COUNT(*) AS record_count FROM {table} GROUP BY {date_col} ORDER BY {date_col} LIMIT 1000"
            rationale = f"Counting records in {table} by {date_col}."
        else:
            sql = f"SELECT COUNT(*) AS total_records FROM {table}"
            rationale = f"Counting total records in {table}."

    # SUM with GROUP BY
    elif any(k in ql for k in sum_kws) and group_col and num_col:
        sql = f"SELECT {group_col}, SUM({num_col}) AS total_{num_col} FROM {table} GROUP BY {group_col} ORDER BY total_{num_col} DESC LIMIT 1000"
        rationale = f"Summing {num_col} in {table} grouped by {group_col}."

    # AVG with GROUP BY
    elif any(k in ql for k in avg_kws) and group_col and num_col:
        sql = f"SELECT {group_col}, AVG({num_col}) AS avg_{num_col} FROM {table} GROUP BY {group_col} ORDER BY avg_{num_col} DESC LIMIT 1000"
        rationale = f"Averaging {num_col} in {table} grouped by {group_col}."

    # AVG with date grouping
    elif any(k in ql for k in avg_kws) and date_col and num_col:
        sql = f"SELECT {date_col}, AVG({num_col}) AS avg_{num_col} FROM {table} GROUP BY {date_col} ORDER BY {date_col} LIMIT 1000"
        rationale = f"Averaging {num_col} in {table} over time ({date_col})."

    # AVG without group
    elif any(k in ql for k in avg_kws) and num_col:
        sql = f"SELECT AVG({num_col}) AS avg_{num_col} FROM {table}"
        rationale = f"Computing average {num_col} from {table}."

    # MAX
    elif any(k in ql for k in max_kws) and num_col:
        sql = f"SELECT MAX({num_col}) AS max_{num_col} FROM {table}"
        rationale = f"Finding maximum {num_col} in {table}."

    # MIN
    elif any(k in ql for k in min_kws) and num_col:
        sql = f"SELECT MIN({num_col}) AS min_{num_col} FROM {table}"
        rationale = f"Finding minimum {num_col} in {table}."

    # GROUP BY only (e.g. "show failures by machine type")
    elif group_col:
        count_label = "record_count"
        sql = f"SELECT {group_col}, COUNT(*) AS {count_label} FROM {table} GROUP BY {group_col} ORDER BY {count_label} DESC LIMIT 1000"
        rationale = f"Counting records in {table} grouped by {group_col}."

    # Time-series: "show X over time / monthly / daily"
    elif date_col and any(k in ql for k in ["over time", "monthly", "daily", "per month", "per day", "trend"]):
        if num_col:
            sql = f"SELECT {date_col}, SUM({num_col}) AS total_{num_col} FROM {table} GROUP BY {date_col} ORDER BY {date_col} LIMIT 1000"
            rationale = f"Summing {num_col} in {table} by {date_col}."
        else:
            sql = f"SELECT {date_col}, COUNT(*) AS record_count FROM {table} GROUP BY {date_col} ORDER BY {date_col} LIMIT 1000"
            rationale = f"Counting records in {table} by {date_col}."

    # Default: show all columns, limited
    else:
        sql = f"SELECT * FROM {table} LIMIT 100"
        rationale = f"Showing records from {table}."

    return {"sql": sql, "rationale": rationale}


# ── Public function ───────────────────────────────────────────────────────────

def nl_to_sql(question: str, schema: dict) -> dict:
    """
    Convert a natural language question to SQL.
    Tries Claude LLM first; falls back to rule-based engine if Claude is unavailable.
    Returns dict with keys: sql, rationale, raw_claude, used_fallback
    """
    raw_claude = ""
    claude_ok = False

    # ── Try Claude ────────────────────────────────────────────────────────────
    try:
        from services.claude_llm import ClaudeLLM
        llm = ClaudeLLM()

        if llm.client and llm.api_key:
            prompt = f"""You are a DuckDB SQL expert. Convert the following natural language question to a valid DuckDB SQL SELECT query.

Available tables and schema:
{_schema_str(schema)}

Rules:
- Only write SELECT statements (no INSERT, UPDATE, DELETE, DROP)
- Add LIMIT 1000 if no limit is specified
- Use proper DuckDB SQL syntax
- Return ONLY valid JSON, no markdown code blocks

Question: {question}

Respond with ONLY this JSON (no other text):
{{"sql": "SELECT ...", "rationale": "Brief explanation of how the query answers the question"}}"""

            raw_claude = llm.ask(prompt)

            # Detect API errors in the response
            error_indicators = [
                "credit balance is too low",
                "LLM error:",
                "API not available",
                "Error code: 4",
            ]
            if any(indicator in raw_claude for indicator in error_indicators):
                raw_claude = raw_claude  # keep for display
            else:
                # Try to parse JSON from Claude's response
                cleaned = re.sub(r'```(?:json)?', '', raw_claude).strip('` \n')
                match = re.search(r'\{.*\}', cleaned, re.DOTALL)
                if match:
                    parsed = json.loads(match.group())
                    sql = parsed.get("sql", "")
                    if sql and sql.strip().upper().startswith("SELECT"):
                        claude_ok = True
                        return {
                            "sql": sql,
                            "rationale": parsed.get("rationale", "Query generated by Claude."),
                            "raw_claude": raw_claude,
                            "used_fallback": False,
                        }

                # Try direct SQL extraction
                sql_match = re.search(r'(SELECT\s+.+?)(?:;|$)', raw_claude, re.IGNORECASE | re.DOTALL)
                if sql_match:
                    claude_ok = True
                    return {
                        "sql": sql_match.group(1).strip(),
                        "rationale": "SQL extracted from Claude response.",
                        "raw_claude": raw_claude,
                        "used_fallback": False,
                    }

    except Exception as e:
        raw_claude = f"Claude unavailable: {e}"

    # ── Rule-based fallback ───────────────────────────────────────────────────
    result = _rule_based_sql(question, schema)
    result["raw_claude"] = raw_claude
    result["used_fallback"] = True
    return result
