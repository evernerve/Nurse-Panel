"""Open requests per bed and the order a nurse should see them in."""
import json
import threading
import time

BEDS = 10

# Most urgent first. A simple default for the demo, not a clinical triage rule.
PRIORITY = ("pain", "drink", "chat", "schedule", "orientation")

# These stay on the board until a nurse marks them done, even if the patient
# ends the conversation at the bed.
NEEDS_NURSE = ("pain", "drink")


class Board:
    def __init__(self, beds: int = BEDS, clock=time.time):
        self.clock = clock
        self._lock = threading.Lock()
        self._beds = {number: {} for number in range(1, beds + 1)}  # need -> time asked

    def update(self, bed: int, need: str, active: bool = True) -> bool:
        """Record a button press. Returns False for an unknown bed or need."""
        if type(bed) is not int or bed not in self._beds or need not in PRIORITY:
            return False
        with self._lock:
            if active:
                self._beds[bed].setdefault(need, self.clock())
            elif need not in NEEDS_NURSE:
                self._beds[bed].pop(need, None)
        return True

    def handle_message(self, payload: bytes) -> bool:
        """An MQTT message such as {"bed": 3, "need": "pain", "active": true}."""
        try:
            data = json.loads(payload)
            return self.update(data["bed"], data["need"], data.get("active", True) is True)
        except (ValueError, KeyError, TypeError):
            return False

    def done(self, bed: int) -> bool:
        if bed not in self._beds:
            return False
        with self._lock:
            self._beds[bed].clear()
        return True

    def snapshot(self) -> dict:
        now = self.clock()
        with self._lock:
            beds = [
                {
                    "bed": number,
                    "requests": [
                        {"need": need, "seconds": int(now - requests[need])}
                        for need in PRIORITY if need in requests
                    ],
                }
                for number, requests in self._beds.items()
            ]
        waiting = [bed for bed in beds if bed["requests"]]
        waiting.sort(key=lambda bed: (PRIORITY.index(bed["requests"][0]["need"]),
                                      -bed["requests"][0]["seconds"]))
        return {"beds": beds, "queue": [bed["bed"] for bed in waiting]}
