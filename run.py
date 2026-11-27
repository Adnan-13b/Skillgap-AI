# run.py
"""
Entrypoint to run the AI Resume Skill Gap Analyser server.
Supports both local execution (defaulting to port 8000) and cloud hosts like Render (using $PORT).
Usage: python run.py
"""

import os
import uvicorn

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1")
    print(f"Starting AI Resume Skill Gap Analyser on http://{host}:{port} ...")
    uvicorn.run("backend.app:app", host=host, port=port, reload=False)
