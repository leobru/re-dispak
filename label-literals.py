#!/usr/bin/env python3
"""Replace ordered ranges of BE constants with literals and a ЛИТЕР card."""

import argparse
from pathlib import Path
import re
import runpy
import sys


ORDER = runpy.run_path(str(Path(__file__).with_name("label-order.py")))


def card(line):
    """Return label, opcode, operand, operand offset; preserve the original text."""
    if not line.strip() or line.lstrip().startswith("*"):
        return None
    match = re.match(r"^(\S+)?[ \t]+(\S+)(?:[ \t]+(.*))?$", line.rstrip("\r\n"))
    if not match:
        raise ValueError(f"не удалось разобрать карту: {line.rstrip()}")
    return (match[1], match[2].upper(), match[3] or "",
            match.start(3) if match[3] is not None else len(line.rstrip("\r\n")))


def operand_end(text):
    quoted = False
    for index, char in enumerate(text):
        if char == "'":
            quoted = not quoted
        elif not quoted and (char.isspace() or char == "*"):
            return index
    if quoted:
        raise ValueError("незакрытый апостроф в операнде")
    return len(text)


def report_ranges(report, labels):
    positions = {label.name: index for index, label in enumerate(labels)}
    result = []
    for line in report.splitlines():
        match = re.match(r"^(\S+) \.\. (\S+):", line)
        if not match:
            if not line.strip() or line.startswith(" ") or line == "Диапазоны не найдены.":
                continue
            raise ValueError(f"неизвестная строка отчёта: {line}")
        first, last = match.groups()
        if first not in positions or last not in positions:
            raise ValueError(f"метки отчёта отсутствуют: {first} .. {last}")
        run = labels[positions[first]:positions[last] + 1]
        if not run or any(label.first is None or label.first[0] >= label.line
                          for label in run) or any(
                left.first >= right.first for left, right in zip(run, run[1:])):
            raise ValueError(f"порядок первых ссылок не совпадает: {first} .. {last}")
        result.append(run)
    return result


def convert(source, min_labels=2, report=None):
    labels = ORDER["read_labels"](source)
    runs = (report_ranges(report, labels) if report is not None else
            list(ORDER["ordered_ranges"](labels)))
    lines = source.splitlines(keepends=True)
    cards = [card(line) for line in lines]
    values, removed, pools = {}, set(), {}
    for run in runs:
        if len(run) < min_labels:
            continue
        # Code and reserved storage have no literal contents.
        if any(cards[label.line - 1][1] != "КОНД" for label in run):
            continue
        start, stop = run[0].line - 1, run[-1].line
        declarations = {label.line - 1 for label in run}
        if any(cards[i] is not None and i not in declarations for i in range(start, stop)):
            raise ValueError(f"между {run[0].name} и {run[-1].name} есть другие карты")
        for label in run:
            if label.name in values:
                raise ValueError(f"пересекающиеся диапазоны: {label.name}")
            operand = cards[label.line - 1][2]
            value = operand[:operand_end(operand)]
            if not value:
                raise ValueError(f"пустая константа {label.name}")
            if label.first[0] >= run[0].line:
                raise ValueError(f"первая ссылка на {label.name} находится после начала пула")
            values[label.name] = value
            removed.add(label.line - 1)
        pools[start] = " ЛИТЕР\r\n" if lines[start].endswith("\r\n") else " ЛИТЕР\n"

    output = []
    for index, (line, parsed) in enumerate(zip(lines, cards)):
        if index in pools:
            output.append(pools[index])
        if index in removed:
            # Keep comments attached to a removed constant as comment cards.
            operand = parsed[2]
            comment = operand[operand_end(operand):].strip()
            if comment:
                output.append(f"* {comment}\n")
            continue
        if parsed:
            _, opcode, operand, offset = parsed
            replacements = [(token, column - 1) for token, column in
                            ORDER["operand_tokens"](operand) if token in values]
            if replacements and opcode in ORDER["DECLARATIONS"]:
                raise ValueError(f"строка {index + 1}: метка пула используется в {opcode}")
            for token, column in reversed(replacements):
                address = operand[:operand_end(operand)]
                # A literal is an address operand; arithmetic on that address
                # cannot be copied into its contents without changing meaning.
                suffix = address[column + len(token):]
                if column != 0 or (suffix and not re.fullmatch(r"\([^()]+\)", suffix)):
                    raise ValueError(f"строка {index + 1}: сложная ссылка на {token}: {address}")
                literal = "=" + values[token]
                line = line[:offset + column] + literal + line[offset + column + len(token):]
        output.append(line)
    return "".join(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--results", type=Path, help="отчёт label-order.py; '-' для stdin")
    parser.add_argument("--min-labels", type=int, default=2)
    parser.add_argument("-o", "--output", type=Path, help="выходной файл (по умолчанию stdout)")
    args = parser.parse_args()
    if args.min_labels < 1:
        parser.error("--min-labels должен быть положительным")
    if args.output and args.output.resolve() == args.file.resolve():
        parser.error("для результата укажите другой файл")
    try:
        report = None
        if args.results:
            report = (sys.stdin.read() if str(args.results) == "-" else
                      args.results.read_text(encoding="utf-8"))
        with args.file.open(encoding="utf-8", newline="") as stream:
            result = convert(stream.read(), args.min_labels, report)
        if args.output:
            with args.output.open("w", encoding="utf-8", newline="") as stream:
                stream.write(result)
        else:
            sys.stdout.write(result)
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f"{args.file}: {error}\n")


if __name__ == "__main__":
    main()
