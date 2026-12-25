# Nurse Panel

The nursing-station side of [Digital Nurse](https://github.com/evernerve/Digital_Nurse): one page that shows which beds are asking for help, and who to see first.

![Nursing station with four beds waiting](docs/media/panel.png)

*Simulation with made-up requests.*

## What it does

- Listens on MQTT topic `button/pressed` for presses from the bedside devices.
- Shows ten beds with their open requests.
- Orders them: pain, drink, chat, schedule, directions, then by waiting time. This is a simple demo default, not a clinical triage rule.
- Keeps pain and drink requests until a nurse clicks **Done**. Other requests also clear when the patient ends the conversation.

## Run it

Needs Python 3.10 or newer.

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m nurse_panel --broker 127.0.0.1     # with an MQTT broker such as Mosquitto
```

Open <http://127.0.0.1:5001>. To try it without a broker:

```sh
python -m nurse_panel --simulate
curl -d '{"bed": 3, "need": "pain"}' http://127.0.0.1:5001/api/request
```

## Message format

```json
{"bed": 3, "need": "pain", "active": true}
```

`need` is `pain`, `drink`, `chat`, `schedule` or `orientation`. `active` is optional and defaults to `true`.

## Tests

```sh
pip install pytest && python -m pytest
```

## Status and limitations

Started in March 2024 as a static page with a separate MQTT listener. In December 2026 the two were joined and finished.

This is a prototype, not a medical system. There is no login, requests are lost on restart, and the MQTT connection is not encrypted or authenticated. Keep it on localhost or a private test network and use only made-up data.
