"""
app.py
------
Main Entry Point for the Smart Attendance Predictor.
Run locally: python app.py
Cloud mode : automatically binds to 0.0.0.0:$PORT when PORT env var is set.

Team Members (1st Year B.Tech CSE):
- Paras     (S26CSEU2330) : Prediction Engine (predictor.py)
- Ankita    (S26CSEU2339) : SQLite Database Layer (database.py)
- Sriyansh  (S26CSEU2403) : Python Web Server & API (server.py)
- Riddhish  (S26CSEU2354) : Interactive Dashboard UI (static/)
"""

import os
import socket
import threading
import webbrowser

from server import create_server


def find_available_port(start_port: int = 8000) -> int:
    """Return `start_port` if free, otherwise ask the OS for an open port."""
    for port in range(start_port, start_port + 10):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return 0


def main() -> None:
    env_port = os.environ.get("PORT")
    is_cloud = env_port is not None

    host = os.environ.get("HOST", "0.0.0.0" if is_cloud else "127.0.0.1")
    port = int(env_port) if env_port else find_available_port(8000)
    server = create_server(host=host, port=port)
    actual_port = server.server_address[1]
    url = f"http://{host}:{actual_port}/"

    print("=" * 62)
    print("   SMART ATTENDANCE PREDICTOR  |  1st Year B.Tech CSE Project")
    print("=" * 62)
    print(f"   Running at : {url}")
    print("   Team       : Paras (S26CSEU2330), Ankita (S26CSEU2339),")
    print("                Sriyansh (S26CSEU2403), Riddhish (S26CSEU2354)")
    print("   Stop       : Press Ctrl + C in this terminal")
    print("=" * 62)

    if not is_cloud:
        threading.Timer(0.75, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Smart Attendance Predictor. Goodbye!")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
