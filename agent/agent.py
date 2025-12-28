import json
from llm import ask_llm
from mcp_client import call_tool

# -----------------------------
# Allowed tools (safety gate)
# -----------------------------
ALLOWED_TOOLS = {
    "get_pod_cpu_usage",
    "get_pod_memory_usage",
    "get_pod_status",
    "get_pod_logs",
    "list_pods",
    "none"
}

# -----------------------------
# Ask LLM to PLAN the action
# -----------------------------
def ask_llm_for_plan(user_input: str) -> dict:
    planner_prompt = f"""
You are an SRE agent planner.

You can choose ONE of the following tools:
- get_pod_cpu_usage(namespace, pod)
- get_pod_memory_usage(namespace, pod)
- get_pod_status(namespace, pod)
- get_pod_logs(namespace, pod)
- list_pods(namespace)

User request:
\"\"\"{user_input}\"\"\"

Rules:
- Respond ONLY in valid JSON
- If no tool is needed, respond exactly with:
  {{ "tool": "none" }}

Otherwise respond like:
{{
  "tool": "<tool_name>",
  "arguments": {{
    "namespace": "<namespace>",
    "pod": "<pod_name>"
  }}
}}
"""

    response = ask_llm(
        "You are a precise infrastructure planner.",
        planner_prompt
    )

    try:
        plan = json.loads(response)
    except Exception:
        raise ValueError("LLM did not return valid JSON")

    return plan


def validate_plan(plan: dict):
    tool = plan.get("tool")

    if tool not in ALLOWED_TOOLS:
        raise ValueError(f"Tool '{tool}' is not allowed")

    if tool == "none":
        return plan

    args = plan.get("arguments", {})

    if "pod" in args:
        # 🔒 DO NOT TRUST LLM NAMESPACE
        namespace, pod = resolve_pod_and_namespace(args["pod"])
        args["namespace"] = namespace
        args["pod"] = pod

    plan["arguments"] = args
    return plan



# -----------------------------
# Execute via MCP
# -----------------------------
def execute_plan(plan: dict):
    if plan["tool"] == "none":
        return None

    return call_tool(plan["tool"], plan["arguments"])


# -----------------------------
# Explain result using LLM
# -----------------------------
def explain_result(user_input: str, plan: dict, result):
    explanation_prompt = f"""
User asked:
{user_input}

Tool used:
{plan["tool"]}

Result from system:
{json.dumps(result, indent=2)}

Explain this clearly to the user.
"""

    return ask_llm(
        "You are an SRE assistant.",
        explanation_prompt
    )

def resolve_pod_and_namespace(pod_hint: str):
    """
    Resolve an LLM-provided pod identifier to a real pod.
    Allows fuzzy matching but enforces uniqueness.
    """
    pods = call_tool("list_pods", {"namespace": "all"})

    # 1️⃣ Exact match first (best case)
    exact = [p for p in pods if p["name"] == pod_hint]
    if exact:
        return exact[0]["namespace"], exact[0]["name"]

    # 2️⃣ Fuzzy match (substring)
    fuzzy = [p for p in pods if pod_hint in p["name"]]

    if len(fuzzy) == 1:
        return fuzzy[0]["namespace"], fuzzy[0]["name"]

    if len(fuzzy) > 1:
        names = [p["name"] for p in fuzzy]
        raise ValueError(
            f"Pod name '{pod_hint}' is ambiguous. Possible matches: {names}"
        )

    raise ValueError(f"Pod '{pod_hint}' does not exist in the cluster")



# -----------------------------
# MAIN LOOP (Interactive Agent)
# -----------------------------
if __name__ == "__main__":
    print("🧠 AutoOps Planner-Based Agent")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ["exit", "quit"]:
            print("👋 Exiting AutoOps Agent")
            break

        try:
            # 1️⃣ Ask LLM what to do
            plan = ask_llm_for_plan(user_input)

            # 2️⃣ Validate plan
            validate_plan(plan)

            # 3️⃣ Execute
            result = execute_plan(plan)

            # 4️⃣ Respond
            if result is None:
                # No tool needed → normal LLM answer
                answer = ask_llm(
                    "You are a helpful assistant.",
                    user_input
                )
                print("\nAgent:", answer, "\n")
            else:
                explanation = explain_result(user_input, plan, result)
                print("\nAgent:", explanation, "\n")

        except Exception as e:
            print(f"\nAgent error: {e}\n")
