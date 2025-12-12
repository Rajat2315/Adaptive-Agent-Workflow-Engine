import re
from typing import Dict, Any

async def extract_functions(state: Dict[str, Any]) -> Dict[str, Any]:
    code = state.get("code", "")
    pattern = r"def\s+(\w+)\s*\(|class\s+(\w+)\s*:"
    matches = re.findall(pattern, code)
    names = []
    for a, b in matches:
        names.append(a or b)
    funcs = []
    for name in names:
        funcs.append({"name": name, "lines": 0})
    return {"functions": funcs}

async def check_complexity(state: Dict[str, Any]) -> Dict[str, Any]:
    functions = state.get("functions", [])
    complexities = {}
    code = state.get("code", "")
    for f in functions:
        name = f.get("name")
        patt = r"def\s+" + re.escape(name) + r"\s*\([^)]*\):\n([\s\S]*?)(?=\ndef|\Z)"
        m = re.search(patt, code)
        body = m.group(1) if m else ""
        score = body.count("if") + body.count("for") + body.count("while") + 1
        complexities[name] = score
        f["lines"] = len(body.splitlines())
    return {"complexities": complexities, "functions": functions}

async def detect_smells(state: Dict[str, Any]) -> Dict[str, Any]:
    code = state.get("code", "")
    complexities = state.get("complexities", {})
    issues = []
    if "TODO" in code:
        issues.append("todo_present")
    for name, c in complexities.items():
        if c > 10:
            issues.append(f"high_complexity_{name}")
    docstring_missing = []
    for f in state.get("functions", []):
        name = f.get("name")
        if f.get("lines", 0) > 0:
            patt = r"def\s+" + re.escape(name) + r"\s*\([^)]*\):\n\s*\"\"\""
            if not re.search(patt, code):
                docstring_missing.append(name)
    for n in docstring_missing:
        issues.append(f"missing_doc_{n}")
    return {"issues": issues, "issue_count": len(issues)}

async def suggest_improvements(state: Dict[str, Any]) -> Dict[str, Any]:
    issues = state.get("issue_count", 0)
    complexities = state.get("complexities", {})
    avg_complexity = 0
    if complexities:
        avg_complexity = sum(complexities.values()) / len(complexities)
    quality_score = max(0.0, 1.0 - min(1.0, issues / 10.0 + avg_complexity / 20.0))
    suggestions = []
    for iss in state.get("issues", []):
        if iss.startswith("missing_doc"):
            suggestions.append("add docstring")
        if iss.startswith("high_complexity"):
            suggestions.append("refactor into smaller functions")
    return {"quality_score": quality_score, "suggestions": suggestions}

TOOLS = {
    "extract_functions": extract_functions,
    "check_complexity": check_complexity,
    "detect_smells": detect_smells,
    "suggest_improvements": suggest_improvements,
}
