from mcp_server.tools.k8s import (
    get_pod_status,
    describe_pod,
    get_pod_logs,
    get_pod_events,
    list_pods,
    detect_common_failures,
)
from mcp_server.tools.prometheus import get_pod_cpu_usage

TOOLS = {
    "get_pod_status": get_pod_status,
    "describe_pod": describe_pod,
    "get_pod_logs": get_pod_logs,
    "get_pod_events": get_pod_events,
    "detect_common_failures": detect_common_failures,
    "get_pod_cpu_usage": get_pod_cpu_usage,
    "list_pods": list_pods,

}
