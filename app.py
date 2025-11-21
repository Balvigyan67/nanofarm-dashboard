from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import threading, queue, time

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

latest_data = {
    "soil": 0,
    "temp": 0,
    "humidity": 0,
    "servo": 0
}

command_queue = queue.Queue()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/command", methods=["POST"])
def api_command():
    data = request.json
    cmd = data.get("cmd")
    command_queue.put(cmd)
    return {"ok": True, "cmd": cmd}

@socketio.on("connect")
def handle_connect():
    emit("sensor_update", latest_data)

def fake_sensor_thread():
    while True:
        latest_data["soil"] += 1
        latest_data["temp"] += 0.1
        latest_data["humidity"] += 0.2
        socketio.emit("sensor_update", latest_data)
        time.sleep(1)

threading.Thread(target=fake_sensor_thread, daemon=True).start()

if __name__ == "__main__":
    print("Starting Nano Farm Dashboard...")
    socketio.run(app, host="0.0.0.0", port=5000)
