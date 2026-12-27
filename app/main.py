import os
from time import perf_counter

from flask import Flask, g, jsonify, request
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Histogram,
    generate_latest,
    multiprocess,
)

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "linux_web_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "linux_web_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
)


@app.before_request
def start_timer():
    if request.endpoint != "metrics":
        g.start_time = perf_counter()


@app.after_request
def record_metrics(response):
    if request.endpoint != "metrics":
        endpoint = request.endpoint or "unknown"

        REQUEST_COUNT.labels(
            request.method,
            endpoint,
            response.status_code,
        ).inc()

        duration = perf_counter() - g.start_time

        REQUEST_LATENCY.labels(
            request.method,
            endpoint,
        ).observe(duration)

    return response


@app.route("/")
def home():
    return """
    <h1>Linux Web Deployment</h1>
    <p>Successfully deployed without Docker!</p>
    <p>Powered by Flask, Gunicorn and Nginx.</p>
    """


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "application": "Linux Web Deployment",
    })


@app.route("/metrics")
def metrics():
    if os.environ.get("PROMETHEUS_MULTIPROC_DIR"):
        registry = CollectorRegistry()
        multiprocess.MultiProcessCollector(registry)
        data = generate_latest(registry)
    else:
        data = generate_latest()

    return data, 200, {"Content-Type": CONTENT_TYPE_LATEST}
