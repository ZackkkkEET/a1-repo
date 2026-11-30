# check.py: checks a Quick Guide project, end to end, in about 10 seconds.
# Run it on the Pi, in the venv, while project.py and app.py are both running:
#     python check.py | tee docs/checkpoint.txt       (November 30)
#     python check.py | tee docs/final.txt            (week of December 7)
import json
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import paho.mqtt.client as mqtt

STATION = "s01"
BASE = f"bench/{STATION}"
WEB = "http://localhost:5000"
results = []


def check(n, ok, what, detail, hint=""):
    results.append(ok)
    print(f"{n} {'PASS' if ok else 'FAIL'}  {what:<40} {detail}", flush=True)
    if not ok and hint:
        print(f"        fix: {hint}", flush=True)


def http(method, url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=body, method=method), timeout=4) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
    except Exception:
        return 0, ""


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


print("Quick Guide check", time.strftime("%Y-%m-%d %H:%M:%S"), "host", socket.gethostname())

# 1  the broker
seen = {}            # name -> number of messages
special = {}         # ui, status, board
heard_cmd = []

def on_message(client, userdata, msg):
    name = msg.topic[len(BASE) + 1:]
    text = msg.payload.decode()
    if name in ("ui", "status", "board"):
        special[name] = text
    elif name == "cmd":
        heard_cmd.append(text)
    else:
        seen[name] = seen.get(name, 0) + 1

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = lambda c, u, f, rc, p: c.subscribe(f"{BASE}/#")
client.on_message = on_message
try:
    client.connect("localhost", 1883)
    client.loop_start()
    time.sleep(0.5)
    broker = client.is_connected()
except OSError:
    broker = False
check(1, broker, "the MQTT broker answers", "localhost:1883" if broker else "no answer",
      "sudo systemctl start mosquitto")
if not broker:
    sys.exit("RESULT 0/7  no broker, nothing else can be checked")

# 2  the project is running
time.sleep(4)        # listen for four seconds
try:
    ui = json.loads(special.get("ui", ""))
except ValueError:
    ui = {}
running = bool(ui) and special.get("status") == "online"
check(2, running, "project.py is running", f"\"{ui.get('title', '?')}\"  status {special.get('status', 'none')}",
      "start it in Terminal B:  python project.py")

# 3  live values
live = sorted(n for n, count in seen.items() if count >= 2)
check(3, bool(live), "values arrive, again and again", ", ".join(live) if live else "nothing in 4 s",
      "project.py must call link.send(...) inside its loop")

# 4  a real board
board = special.get("board", "none")
check(4, board not in ("none", "unknown") and "SIMULATOR" not in board, "the hardware is real", board,
      "run project.py without --sim, with your board plugged in")

# 5  the dashboard
code, _ = http("GET", WEB + "/")
ip = lan_ip()
code2 = http("GET", f"http://{ip}:5000/")[0] if ip and not ip.startswith("127.") else 0
check(5, code == 200 and code2 == 200, "the dashboard answers", f"localhost {code}, {ip} {code2}",
      "start it in Terminal A:  python app.py")

# 6  the dashboard shows the project's values
code, body = http("GET", WEB + "/api/state")
try:
    shown = json.loads(body).get("values", {})
except ValueError:
    shown = {}
check(6, bool(live) and all(n in shown for n in live), "the dashboard has the values",
      ", ".join(f"{n}={shown[n]}" for n in live if n in shown) or "none",
      "restart app.py after project.py is running")

# 7  a control goes all the way back
controls = ui.get("controls", {})
buttons = ui.get("buttons", [])
if controls:
    name = sorted(controls)[0]
    value = controls[name]
    value = int(value) if isinstance(value, float) and value == int(value) else value
elif buttons:
    name, value = buttons[0], 1
else:
    name, value = None, None
if name is None:
    check(7, False, "a control reaches the project", "the project has no control and no button",
          "give Link(...) at least one entry in controls= or buttons=")
else:
    try:                                   # send the value the page has now, so nothing changes
        now = json.loads(body).get("controls", {}).get(name, value)
        value = now if name in controls else value
        value = int(value) if isinstance(value, float) and value == int(value) else value
    except ValueError:
        pass
    code, _ = http("POST", WEB + "/api/set", {"name": name, "value": value})
    time.sleep(1)
    check(7, code == 200 and any(c.startswith(name + ":") for c in heard_cmd),
          f"control '{name}' reaches the project", f"{code} heard {heard_cmd[-1:]}",
          "is app.py the Quick Guide version?")

client.loop_stop()
client.disconnect()
print(f"RESULT {sum(results)}/7  project \"{ui.get('title', '?')}\"  board: {board}  "
      f"host {socket.gethostname()}  {time.strftime('%Y-%m-%d %H:%M')}")
