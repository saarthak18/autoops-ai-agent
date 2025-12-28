import requests

PROMETHEUS_URL = "http://localhost:9090"

def query_prometheus(promql: str):
    response = requests.get(
        f"{PROMETHEUS_URL}/api/v1/query",
        params={"query": promql},
        timeout=5
    )
    response.raise_for_status()
    return response.json()

def get_pod_cpu_usage(namespace: str, pod: str):
    promql = (
        f'sum(rate(container_cpu_usage_seconds_total{{'
        f'namespace="{namespace}", '
        f'pod=~"{pod}.*", '
        f'container!="POD", '
        f'container!=""'
        f'}}[5m]))'
    )

    result = query_prometheus(promql)

    # Normalize empty result
    values = result["data"]["result"]
    cpu = float(values[0]["value"][1]) if values else 0.0

    return {
        "namespace": namespace,
        "pod": pod,
        "cpu_cores": cpu,
        "raw": values
    }

if __name__ == "__main__":
    print(get_pod_cpu_usage("kube-system", "coredns-7d764666f9-b2z9w"))
