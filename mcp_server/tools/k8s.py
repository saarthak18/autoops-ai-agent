from kubernetes import client, config

# Load kubeconfig (works with kind)
config.load_kube_config()

core_v1 = client.CoreV1Api()

def list_pods(namespace: str):
    if namespace == "all":
        pods = core_v1.list_pod_for_all_namespaces()
    else:
        pods = core_v1.list_namespaced_pod(namespace)

    result = []
    for p in pods.items:
        result.append({
            "name": p.metadata.name,
            "namespace": p.metadata.namespace,
            "phase": p.status.phase,
            "restarts": sum(
                cs.restart_count for cs in (p.status.container_statuses or [])
            ),
            "ready": all(
                c.ready for c in (p.status.container_statuses or [])
            ) if p.status.container_statuses else False
        })

    return result


def get_pod_status(namespace: str, pod: str):
    p = core_v1.read_namespaced_pod(pod, namespace)
    return {
        "name": p.metadata.name,
        "namespace": namespace,
        "phase": p.status.phase,
        "conditions": [
            {
                "type": c.type,
                "status": c.status,
                "reason": c.reason,
                "message": c.message
            } for c in (p.status.conditions or [])
        ]
    }


def describe_pod(namespace: str, pod: str):
    p = core_v1.read_namespaced_pod(pod, namespace)
    return {
        "node": p.spec.node_name,
        "start_time": str(p.status.start_time),
        "containers": [
            {
                "name": c.name,
                "image": c.image,
                "ready": cs.ready,
                "restart_count": cs.restart_count,
                "state": cs.state.to_dict()
            }
            for c, cs in zip(p.spec.containers, p.status.container_statuses or [])
        ]
    }


def get_pod_logs(namespace: str, pod: str, container: str = None, tail: int = 100):
    return core_v1.read_namespaced_pod_log(
        name=pod,
        namespace=namespace,
        container=container,
        tail_lines=tail
    )


def get_pod_events(namespace: str, pod: str):
    events = core_v1.list_namespaced_event(
        namespace=namespace,
        field_selector=f"involvedObject.name={pod}"
    )
    return [
        {
            "reason": e.reason,
            "message": e.message,
            "type": e.type,
            "time": str(e.last_timestamp)
        }
        for e in events.items
    ]


def detect_common_failures(namespace: str, pod: str):
    p = core_v1.read_namespaced_pod(pod, namespace)
    issues = []

    for cs in p.status.container_statuses or []:
        state = cs.state

        if state.waiting:
            issues.append({
                "container": cs.name,
                "issue": state.waiting.reason,
                "message": state.waiting.message
            })

        if state.terminated:
            issues.append({
                "container": cs.name,
                "issue": state.terminated.reason,
                "exit_code": state.terminated.exit_code
            })

        if cs.restart_count > 3:
            issues.append({
                "container": cs.name,
                "issue": "HighRestartCount",
                "restarts": cs.restart_count
            })

    return issues


if __name__ == "__main__":
    print(get_pod_status("kube-system", "coredns-7d764666f9-b2z9w"))
    print(detect_common_failures("kube-system", "coredns-7d764666f9-b2z9w"))
