from app.engine.models import GraphSpec

CODE_REVIEW_GRAPH = GraphSpec.model_validate({
    "name": "code_review_mini",
    "nodes": {
        "extract": {"tool": "extract_functions"},
        "check_complexity": {"tool": "check_complexity"},
        "detect_issues": {"tool": "detect_smells"},
        "suggest_improvements": {"tool": "suggest_improvements", "loop_until": "state.get('quality_score',0) >= state.get('quality_threshold',0.8)", "max_iterations": 5}
    },
    "edges": {
        "extract": ["check_complexity"],
        "check_complexity": ["detect_issues"],
        "detect_issues": ["suggest_improvements"],
        "suggest_improvements": []
    },
    "start_node": "extract"
})
