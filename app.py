from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        "message": "A simple app to showcase CICD knowledge!",
        "status": "running",
        "version": "1.0.0"
    })

@app.route('/health')
def health():
    return jsonify({"status": "healthy"}), 200

@app.route('/info')
def info():
    return jsonify({
        "app": "Devops Demo 1",
        "description": "Simple app for CI/CD pipeline practice"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)