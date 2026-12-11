import argparse
import json
import os
import threading
import time
from pathlib import Path
from flask import Flask, jsonify, send_from_directory
import paho.mqtt.client as mqtt

TOPIC = 'IDD/livingpagoda/zz979-ys2473/dashboard'
app = Flask(__name__)
lock = threading.Lock()
latest = {'connected': False, 'received': None, 'rooms': {}}

@app.get('/')
def index():
    return send_from_directory(Path(__file__).parent, 'dashboard.html')

@app.get('/api/status')
def status():
    with lock:
        age = None if latest['received'] is None else time.monotonic() - latest['received']
        return jsonify(connected=latest['connected'], live=latest['connected'] and age is not None and age < 3,
                       age=age, rooms=latest['rooms'])

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--broker', default='farlab.infosci.cornell.edu')
    parser.add_argument('--mqtt-port', type=int, default=1883)
    parser.add_argument('--topic', default=TOPIC)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=5001)
    args = parser.parse_args()
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if os.environ.get('MQTT_USER'):
        client.username_pw_set(os.environ['MQTT_USER'], os.environ.get('MQTT_PASSWORD'))
    def on_connect(c, u, flags, rc, props):
        with lock:
            latest.update(connected=not rc.is_failure, received=None)
        print('MQTT:', rc, flush=True)
        if not rc.is_failure:
            c.subscribe(args.topic)
    def on_disconnect(c, u, flags, rc, props):
        with lock:
            latest.update(connected=False, received=None)
    def on_message(c, u, msg):
        if msg.retain:
            return
        try:
            data = json.loads(msg.payload)
            rooms = {}
            for name, channel in [('A', 15), ('B', 10)]:
                r = data['rooms'][name]
                state = r['state']
                level = float(r['brightness'])
                if state not in ('OFFLINE','EMPTY','OCCUPIED','STANDING','RESTING','UNKNOWN','HOLD','FADING') or not 0 <= level <= 100:
                    return
                rooms[name] = {'state': state, 'brightness': level, 'channel': channel}
            with lock:
                latest.update(received=time.monotonic(), rooms=rooms)
        except (ValueError, TypeError, KeyError):
            pass
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    client.connect_async(args.broker, args.mqtt_port, 15)
    client.loop_start()
    try:
        app.run(host=args.host, port=args.port, debug=False, use_reloader=False)
    finally:
        client.disconnect()
        client.loop_stop()

if __name__ == '__main__':
    main()
