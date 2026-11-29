
#!/bin/sh
set -e

echo "Starting InvoiceAI Python ML service..."

cd /app/ml-service

/opt/venv/bin/python -m uvicorn main:app \
    --host 127.0.0.1 \
    --port 8000 &

ML_PID=$!

NODE_PID=""

cleanup() {
    echo "Stopping InvoiceAI services..."

    if [ -n "$NODE_PID" ]; then
        kill "$NODE_PID" 2>/dev/null || true
    fi

    kill "$ML_PID" 2>/dev/null || true

    if [ -n "$NODE_PID" ]; then
        wait "$NODE_PID" 2>/dev/null || true
    fi

    wait "$ML_PID" 2>/dev/null || true
}

trap cleanup EXIT INT TERM

echo "Waiting for Python ML service..."

until curl --silent --fail http://127.0.0.1:8000/ > /dev/null; do
    if ! kill -0 "$ML_PID" 2>/dev/null; then
        echo "Python ML service failed to start."
        exit 1
    fi

    sleep 2
done

echo "Python ML service is ready."
echo "Starting InvoiceAI Node.js backend..."

cd /app/backend

node server.js &
NODE_PID=$!

wait "$NODE_PID"
