
# FaultLens AI - Dependency Graph

DEPENDENCIES = {
    "CPU": ["API"],
    "Memory": ["API"],
    "API": ["Database"],
    "Database": []
}


def simulate_dependency_failure(failed_component):

    if failed_component not in DEPENDENCIES:
        return {
            "error": "Unknown component"
        }

    affected_components = []
    failure_path = []
    visited = set()

    def find_affected(component):

        for dependent in DEPENDENCIES[component]:

            if dependent not in visited:

                visited.add(dependent)
                affected_components.append(dependent)
                failure_path.append(
                    f"{component} -> {dependent}"
                )

                find_affected(dependent)

    find_affected(failed_component)

    if affected_components:
        explanation = (
            f"{failed_component} failure may affect "
            + ", ".join(affected_components)
        )
    else:
        explanation = (
            f"No dependent components are affected "
            f"by {failed_component} failure"
        )

    return {
        "failed_component": failed_component,
        "affected_components": affected_components,
        "total_affected": len(affected_components),
        "failure_path": failure_path,
        "failure_explanation": explanation
    }
