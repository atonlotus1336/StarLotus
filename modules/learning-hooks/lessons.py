"""Offline educational cards for a host's final prose output."""
import argparse
import json
from pathlib import Path
import sys

LIMIT = 65536
MARK = "Learning break · "


def require(test):
    if not test:
        raise ValueError("Invalid lesson configuration")


def unique(pairs):
    fields = dict(pairs)
    require(len(fields) == len(pairs))
    return fields


def line(value, limit):
    require(type(value) is str and 0 < len(value) <= limit
            and value.strip() == value and value.isprintable())
    return value


def read_config(path):
    require(path.is_file() and not path.is_symlink())
    with path.open("rb") as source:
        return source.read(LIMIT + 1)


def parse(raw):
    """Accept only small, reviewed UTF-8 data decks. Never evaluate a template."""
    require(type(raw) is bytes and len(raw) <= LIMIT)
    data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    require(type(data) is dict and set(data) == {"version", "every", "style", "cards"})
    require(type(data["version"]) is int and data["version"] == 1)
    require(type(data["every"]) is int and 1 <= data["every"] <= 100)
    require(data["style"] in ("compact", "full"))
    require(type(data["cards"]) is list and 1 <= len(data["cards"]) <= 100)
    for card in data["cards"]:
        require(type(card) is dict and set(card) == {"topic", "term", "details"})
        line(card["topic"], 48)
        line(card["term"], 128)
        require(type(card["details"]) is list and 1 <= len(card["details"]) <= 10)
        labels = set()
        for pair in card["details"]:
            require(type(pair) is list and len(pair) == 2)
            label = line(pair[0], 36).casefold()
            require(label not in labels)
            labels.add(label)
            line(pair[1], 320)
    return data


def render(data, turn):
    require(type(turn) is int and turn > 0)
    position, remainder = divmod(turn - 1, data["every"])
    if remainder:
        return ""
    card = data["cards"][position % len(data["cards"])]
    output = [MARK + card["topic"] + " · " + card["term"]]
    if data["style"] == "full":
        for label, value in card["details"]:
            if label.casefold() == "word by word":
                label = "WORD BY WORD"
            output.append(f"{label}: {value}")
    return "\n".join(output)


def protected(text):
    stripped = text.lstrip("\ufeff \t\r\n")
    if (not stripped.strip() or MARK in text or "WORD BY WORD:" in text.upper()
            or "```" in text or "~~~" in text
            or stripped.startswith(("{", "[", "<", "---", "#!"))
            or any(ord(c) < 32 and c not in "\r\n\t" for c in text)):
        return True
    try:
        json.loads(stripped)
    except json.JSONDecodeError:
        return False
    return True


def extend(reply, *, kind=None, final=False, turn=None, suppress=False,
           mode="auto", config=None):
    """Default to no change. The host, never reply text, supplies the output contract."""
    if (mode not in ("auto", "on") or kind != "prose" or final is not True
            or suppress is not False or type(turn) is not int or turn < 1
            or type(reply) not in (bytes, str) or not reply or len(reply) > 1000000):
        return reply
    try:
        text = reply.decode("utf-8") if type(reply) is bytes else reply
        if protected(text):
            return reply
        if config is None:
            config = read_config(Path(__file__).with_name("example.json"))
        lesson = render(parse(config), turn)
        if not lesson:
            return reply
        suffix = "\n\n" + lesson
        return reply + (suffix.encode("utf-8") if type(reply) is bytes else suffix)
    except (ValueError, OSError, RecursionError):
        return reply


def demo():
    reply = "The draft is ready for review."
    payload = '{"approved":false}\r\n'
    args = dict(turn=1, final=True, kind="prose")
    first = extend(reply, **args)
    values = dict(original=reply, lesson=first, next_card=extend(reply, **dict(args, turn=2)),
                  skipped=extend(reply, suppress=True, **args),
                  structured=extend(payload, turn=1, final=True, kind="json"),
                  off=extend(reply, mode="off", **args))
    if (not first.startswith(reply + "\n\n" + MARK) or "WORD BY WORD:" not in first
            or first == values["next_card"] or values["skipped"] != reply
            or values["structured"] != payload or values["off"] != reply
            or extend(payload, **args) != payload or extend(first, **args) != first):
        raise RuntimeError("Lesson checks failed")
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--self-test", action="store_true")
    action.add_argument("--demo", action="store_true")
    action.add_argument("--check", action="store_true")
    action.add_argument("--filter", action="store_true")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--turn", type=int)
    parser.add_argument("--kind")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--skip", action="store_true")
    parser.add_argument("--mode", default="auto", choices=("auto", "on", "watch", "off"))
    args = parser.parse_args()
    if args.self_test or args.demo:
        values = demo()
        print("PASS" if args.self_test else json.dumps(values, indent=2))
        return
    if args.check:
        try:
            data = parse(read_config(args.config or Path(__file__).with_name("example.json")))
        except (ValueError, OSError, RecursionError):
            parser.error("Cannot validate this lesson file.")
        print(json.dumps(dict(cards=len(data["cards"]), every=data["every"], style=data["style"])))
        return
    original = sys.stdin.buffer.read()
    config = None
    if args.config:
        try:
            config = read_config(args.config)
        except (ValueError, OSError):
            config = b""
    sys.stdout.buffer.write(extend(original, kind=args.kind, turn=args.turn, final=args.final,
                                   mode=args.mode, suppress=args.skip, config=config))


if __name__ == "__main__":
    main()
