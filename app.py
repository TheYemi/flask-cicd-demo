from flask import Flask, jsonify, request
from datetime import datetime

app = Flask(__name__)

visits = []


@app.route('/')
def home():
    visit = {
        'timestamp': datetime.now().isoformat(),
        'ip': request.remote_addr
    }
    visits.append(visit)

    return jsonify({
        "message": "Welcome to Multi-Container Flask!",
        "status": "running",
        "version": "2.0.0",
        "total_visits": len(visits)
    })


@app.route('/health')
def health():
    return jsonify({"status": "healthy"}), 200


@app.route('/visits')
def get_visits():
    return jsonify({
        "recent_visits": visits[-10:],
        "total_count": len(visits)
    })

@app.route('/info')
def info():
    return jsonify({
        "app_name": "Multi-Container Flask",
        "version": "2.0.0",
        "description": "A Flask application with CI/CD pipeline"
    }), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)