# app.py: the project dashboard. The Last Week server, made general.
# It shows whatever your project sends, and it sends your clicks back.
# You do not need to edit this file: project.py decides what appears on the page.
#
#   project.py --MQTT-->  state (a dict)  --HTTP-->  the page        (values)
#   project.py <--MQTT--  /api/set        <--HTTP--  the page        (controls, buttons)
import json
import time
import paho.mqtt.client as mqtt
from flask import Flask, jsonify, render_template, request

STATION = "s01"
BASE = f"bench/{STATION}"
state = {"station": STATION, "title": "No project is running yet", "chart": "", "line": "",
         "controls": {}, "buttons": [], "values": {}, "status": "unknown",
         "board": "?", "updated": None}

def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe(f"{BASE}/#")

def on_message(client, userdata, msg):
    name = msg.topic[len(BASE) + 1:]
    text = msg.payload.decode()
    if name == "ui":                             # the project describes its page
        try:
            ui = json.loads(text)
        except ValueError:
            return
        for key in ("title", "chart", "line", "controls", "buttons"):
            state[key] = ui.get(key, state[key])
        state["values"] = {}
    elif name in ("status", "board"):
        state[name] = text
    elif name == "cmd":                          # someone set a control
        key, _, value = text.partition(":")
        if key in state["controls"]:
            try:
                state["controls"][key] = float(value)
            except ValueError:
                state["controls"][key] = value
    else:                                        # a value to show
        try:
            number = float(text)
            state["values"][name] = int(number) if number.is_integer() else number
        except ValueError:
            state["values"][name] = text
        state["updated"] = time.strftime("%H:%M:%S")

mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqttc.on_connect = on_connect
mqttc.on_message = on_message
mqttc.connect("localhost", 1883)
mqttc.loop_start()

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("dashboard.html")

@app.route("/api/state")
def api_state():
    return jsonify(state)

@app.route("/api/set", methods=["POST"])
def api_set():
    name = request.form.get("name", "")
    value = request.form.get("value", "1")
    if name not in state["controls"] and name not in state["buttons"]:
        return jsonify(ok=False, error=f"no control named {name}"), 404
    if ":" in value or len(value) > 60:
        return jsonify(ok=False, error="value too long, or it contains ':'"), 400
    mqttc.publish(f"{BASE}/cmd", f"{name}:{value}")
    return jsonify(ok=True, name=name, value=value)

app.run(host="0.0.0.0", port=5000)
