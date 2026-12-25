from nurse_panel.board import Board
from nurse_panel.web import create_app


class Clock:
    now = 0.0

    def __call__(self):
        return self.now


def test_queue_orders_by_urgency_then_waiting_time():
    clock = Clock()
    board = Board(clock=clock)
    board.update(1, "schedule")
    board.update(2, "drink")
    clock.now = 10
    board.update(3, "pain")
    board.update(4, "drink")
    assert board.snapshot()["queue"] == [3, 2, 4, 1]


def test_pain_stays_until_a_nurse_marks_it_done():
    board = Board()
    board.update(5, "pain")
    board.update(5, "pain", active=False)
    assert board.snapshot()["queue"] == [5]
    assert board.done(5)
    assert board.snapshot()["queue"] == []


def test_information_requests_clear_when_the_conversation_ends():
    board = Board()
    board.update(5, "chat")
    board.update(5, "chat", active=False)
    assert board.snapshot()["queue"] == []


def test_repeated_press_keeps_the_original_time():
    clock = Clock()
    board = Board(clock=clock)
    board.update(1, "pain")
    clock.now = 30
    board.update(1, "pain")
    assert board.snapshot()["beds"][0]["requests"][0]["seconds"] == 30


def test_bad_messages_are_rejected():
    board = Board()
    for payload in (b"pain", b"[]", b'{"bed": 99, "need": "pain"}', b'{"bed": 1, "need": "x"}',
                    b'{"bed": "1", "need": "pain"}', b'{"bed": true, "need": "pain"}',
                    b'{"bed": [1], "need": "pain"}', b"\xff"):
        assert not board.handle_message(payload), payload
    assert board.handle_message(b'{"bed": 1, "need": "pain"}')


def test_web():
    board = Board()
    client = create_app(board, simulate=True).test_client()
    assert b"Nursing Station" in client.get("/").data
    assert client.post("/api/request", json={"bed": 2, "need": "drink"}).json["queue"] == [2]
    assert client.post("/api/beds/2/done").status_code == 415
    assert client.post("/api/beds/2/done", json={}).json["queue"] == []
    assert client.post("/api/beds/42/done", json={}).status_code == 404


def test_fake_requests_need_simulation_mode():
    assert create_app(Board()).test_client().post("/api/request", json={}).status_code == 404
