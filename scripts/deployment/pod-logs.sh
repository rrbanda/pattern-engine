#!/bin/bash
# View logs for Pattern Engine pod containers

POD_NAME="pattern-engine-pod"
BACKEND_CONTAINER="pattern-engine-backend"
UI_CONTAINER="pattern-engine-ui"

# Check which container logs to show
case "$1" in
    backend|api)
        echo "📋 Backend Logs (Ctrl+C to exit):"
        podman logs -f $BACKEND_CONTAINER
        ;;
    ui|streamlit)
        echo "📋 UI Logs (Ctrl+C to exit):"
        podman logs -f $UI_CONTAINER
        ;;
    both|all|"")
        echo "📋 Showing both containers (Ctrl+C to exit):"
        echo ""
        podman logs -f $BACKEND_CONTAINER 2>&1 | sed 's/^/[BACKEND] /' &
        podman logs -f $UI_CONTAINER 2>&1 | sed 's/^/[UI] /'
        ;;
    *)
        echo "Usage: $0 [backend|ui|both]"
        echo ""
        echo "Options:"
        echo "  backend  - Show backend (LangGraph API) logs"
        echo "  ui       - Show UI (Streamlit) logs"
        echo "  both     - Show both (default)"
        exit 1
        ;;
esac

