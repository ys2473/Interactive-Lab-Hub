                while not stop.is_set():
                    ok, frame = cap.read()
                    if not ok:
                        raise RuntimeError('Camera frame unavailable')
                    result = model.predict(frame, imgsz=320, conf=args.conf,
                                           classes=[0], verbose=False)[0]
                    update('A', len(result.boxes) > 0)
            except Exception as exc:
                offline('A')
                print(f'Room A camera error: {exc}; retrying', flush=True)
            finally:
                if cap is not None:
                    cap.release()
            stop.wait(2)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if os.environ.get('MQTT_USER'):
        client.username_pw_set(os.environ['MQTT_USER'], os.environ.get('MQTT_PASSWORD'))

    def on_connect(client, userdata, flags, reason_code, properties):
        print(f'MQTT connection: {reason_code}', flush=True)
        if not reason_code.is_failure:
            client.subscribe(args.topic, qos=0)

    def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
        offline('B')
        print(f'MQTT disconnected: {reason_code}', flush=True)

    def on_message(client, userdata, msg):
        if msg.retain:  # never use a stale retained occupancy reading
            return
        try:
            data = json.loads(msg.payload)
            if not isinstance(data, dict):
                return
            if data.get('online') is False:
                offline('B')
            elif data.get('online') is True and type(data.get('present')) is bool:
                update('B', data['present'])
        except (ValueError, TypeError):
            return

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    client.reconnect_delay_set(1, 10)

    def brightness(room, now):
        if room['update'] is None or now - room['update'] > args.timeout:
            return 'OFFLINE', 0.0
        if room['present']:
            return 'OCCUPIED', 1.0
        elapsed = float('inf') if room['seen'] is None else now - room['seen']
        if elapsed < args.hold:
            return 'HOLD', 1.0
        if args.fade > 0 and elapsed < args.hold + args.fade:
            return 'FADING', max(0.0, 1.0 - (elapsed - args.hold) / args.fade)
        return 'EMPTY', 0.0

    pca = None
    i2c = None
    leds = {}
    worker = None
    network_started = False
    try:
        i2c = board.I2C()
        pca = PCA9685(i2c, address=0x40)
        pca.frequency = 1000
        for name, channel in (('A', 15), ('B', 10)):
            leds[name] = pca.channels[channel]
            leds[name].duty_cycle = 0
        client.connect_async(args.broker, args.port, keepalive=15)
        client.loop_start()
        network_started = True
        worker = threading.Thread(target=camera_worker, daemon=True)
        worker.start()
        previous = {}
        duties = {}
        print('Master ready: A=CH15, B=CH10. Ctrl+C to stop.', flush=True)
        while not stop.is_set():
            with lock:
                snapshot = {name: room.copy() for name, room in rooms.items()}
            now = time.monotonic()
            for name, room in snapshot.items():
                state, level = brightness(room, now)
                duty = round(65535 * level ** 2)
                if duties.get(name) != duty:
                    leds[name].duty_cycle = duty
                    duties[name] = duty
                if previous.get(name) != state:
                    print(f'Room {name}: {state} | brightness {level:.0%}', flush=True)
                    previous[name] = state
            stop.wait(0.02)
    except KeyboardInterrupt:
        print('Stopping master...', flush=True)
    finally:
        stop.set()
        for led in leds.values():
            try:
                led.duty_cycle = 0
            except Exception as exc:
                print(f'LED cleanup: {exc}', flush=True)
        if pca is not None:
            pca.deinit()
        if network_started:
            client.disconnect()
            client.loop_stop()
        if worker is not None:
            worker.join(timeout=3)
        if i2c is not None:
            i2c.deinit()


if __name__ == '__main__':
    main()
