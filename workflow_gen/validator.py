"""Validation logic for n8n workflow JSON structure."""

_REQUIRED_WORKFLOW_KEYS = {"nodes", "connections"}
_REQUIRED_NODE_KEYS = {"type", "name", "position", "parameters"}


def validate_workflow(workflow_json: dict) -> dict:
    """Validate an n8n workflow JSON dict for required structure.

    Checks that the workflow has the required top-level fields and that each
    node contains the required keys.

    Args:
        workflow_json: Dict representing an n8n workflow (parsed from JSON).

    Returns:
        Dict with keys:
            - valid (bool): True if no errors were found.
            - errors (list[str]): List of error messages; empty if valid.

    Example:
        >>> result = validate_workflow({"nodes": [], "connections": {}})
        >>> result["valid"]
        True
    """
    errors: list[str] = []

    missing_top = _REQUIRED_WORKFLOW_KEYS - set(workflow_json.keys())
    for key in sorted(missing_top):
        errors.append(f"Missing required top-level field: '{key}'")

    nodes = workflow_json.get("nodes")
    if not isinstance(nodes, list):
        errors.append("'nodes' must be a list")
    else:
        if len(nodes) == 0:
            errors.append("Workflow must have at least one node")
        for i, node in enumerate(nodes):
            if not isinstance(node, dict):
                errors.append(f"Node at index {i} is not an object")
                continue
            missing_node = _REQUIRED_NODE_KEYS - set(node.keys())
            for key in sorted(missing_node):
                name = node.get("name", f"index {i}")
                errors.append(f"Node '{name}' missing required field: '{key}'")
            position = node.get("position")
            if position is not None and (
                not isinstance(position, list) or len(position) != 2
            ):
                name = node.get("name", f"index {i}")
                errors.append(f"Node '{name}' position must be a [x, y] array")

    connections = workflow_json.get("connections")
    if connections is not None and not isinstance(connections, dict):
        errors.append("'connections' must be an object")

    return {"valid": len(errors) == 0, "errors": errors}
