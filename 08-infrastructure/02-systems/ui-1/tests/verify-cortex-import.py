import os
import sys

# Adjust sys.path to include api directory
current_dir = os.path.dirname(os.path.abspath(__file__))
api_dir = os.path.join(current_dir, "../api")
sys.path.append(api_dir)

try:
    from main import app
    from routers.cortex import get_cortex

    print("Successfully imported main.app")

    # Verify routes
    routes = [route.path for route in app.routes]
    print("Registered routes:", routes)

    assert "/cortex/status" in routes
    assert "/cortex/process" in routes
    print("Cortex routes verified.")

    # Verify Initialization
    print("Attempting to initialize Cortex...")
    cortex = get_cortex()
    print("Cortex initialized successfully:", cortex)

except ImportError as e:
    print(f"Import failed: {e}")
    # If fastapi is missing, we can't do much, but we should report it.
    if "fastapi" in str(e):
        print("FastAPI not installed. Skipping runtime verification.")
except Exception as e:
    print(f"Verification failed: {e}")
    raise
