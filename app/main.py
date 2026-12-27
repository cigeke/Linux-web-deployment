from flask import Flask, jsonify

app = Flask(__name__)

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
        "application": "Linux Web Deployment"
    })
