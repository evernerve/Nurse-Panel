"""Listens for button presses from the bedside devices (the Digital_Nurse repository)."""
TOPIC = "button/pressed"


def listen(board, broker: str, port: int = 1883):
    import paho.mqtt.client as mqtt

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    def on_connect(client, userdata, flags, reason_code, properties):
        client.subscribe(TOPIC, qos=1)  # here, so it is renewed after a reconnect

    def on_message(client, userdata, message):
        if not board.handle_message(message.payload):
            print("Ignored a malformed message")

    client.on_connect = on_connect
    client.on_message = on_message
    client.connect_async(broker, port)
    client.loop_start()
    return client
