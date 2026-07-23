"""
run.py
------
The single entry point to start the Flask development server.

Run with:  python run.py
Then open: http://127.0.0.1:5000 in your browser
"""

from app import create_app

app = create_app()

if __name__ == "__main__":
    # debug=True gives you auto-reload + detailed error pages while developing.
    # Always set this to False in a real production deployment.
    app.run(debug=True)
