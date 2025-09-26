import os
import sys
from defender.apps import create_app
from defender.models.gradient_boosting_model import GradientBoostingAvModel


if __name__ == "__main__":
    # Path to the model file (relative to working directory /opt/defender/)
    model_path = os.path.join("models", "gradient_boosting_model.pkl")
    
    # Ensure model file exists
    if not os.path.isfile(model_path):
        print(f"[ERROR] Model file not found at {model_path}", file=sys.stderr)
        sys.exit(1)
    
    # Initialize the model
    try:
        model = GradientBoostingAvModel(model_path)
        print(f"[INFO] Successfully loaded model from {model_path}")
    except Exception as e:
        print(f"[ERROR] Failed to load model: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Create Flask app
    app = create_app(model)
    
    # Get port from command line argument or default to 8080
    port = int(sys.argv[1]) if len(sys.argv) == 2 else 8080
    
    print(f"[INFO] Starting antivirus service on port {port}")
    print(f"[INFO] Usage: curl -XPOST --data-binary @somefile http://127.0.0.1:{port}/ -H 'Content-Type: application/octet-stream'")
    
    # Use gevent WSGI server for better performance
    try:
        from gevent.pywsgi import WSGIServer
        http_server = WSGIServer(('0.0.0.0', port), app)
        http_server.serve_forever()
    except ImportError:
        # Fallback to Flask's development server
        print("[WARNING] gevent not available, using Flask development server")
        app.run(host='0.0.0.0', port=port, debug=False)