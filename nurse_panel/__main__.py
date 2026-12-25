import argparse
import os

from .board import Board
from .mqtt import listen
from .web import create_app


def main() -> None:
    parser = argparse.ArgumentParser(prog="nurse_panel", description="Nursing station panel")
    parser.add_argument("--broker", default=os.environ.get("MQTT_BROKER"),
                        help="MQTT broker the bedside devices publish to")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5001)
    parser.add_argument("--simulate", action="store_true",
                        help="accept made-up requests on POST /api/request")
    args = parser.parse_args()
    if not args.broker and not args.simulate:
        parser.error("give --broker (or MQTT_BROKER), or use --simulate")

    board = Board()
    if args.broker:
        listen(board, args.broker)
    print(f"Nursing station: http://{args.host}:{args.port}")
    create_app(board, args.simulate).run(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
