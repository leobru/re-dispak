#!/usr/bin/env python3
"""Find consecutive BE КОНД labels ordered by their first references.

This is a textual analysis of UTF-8 BE source, without macro expansion.
Labels occupy the first column; operands end at unquoted whitespace (the
remaining text is a comment). Quoted constants are not references.
Only КОНД labels whose names begin with a letter enter the declaration order.
Ranges include only labels referenced before their declaration.
"""

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys


# These cards name modules or declare interfaces rather than use addresses.
DECLARATIONS = {"СТАРТ", "START", "CTAPT", "ВНЕШ", "ВХОД", "ФИНИШ"}
TOKEN = re.compile(r"[\w&.$/]+", re.UNICODE)


@dataclass
class Label:
    name: str
    line: int
    first: tuple[int, int] | None = None


def operand_tokens(text):
    """Yield (spelling, column) outside quotes and before a trailing comment."""
    quoted = False
    visible = []
    for char in text:
        if char == "'":
            quoted = not quoted
            visible.append(" ")
        elif quoted:
            visible.append(" ")
        elif char.isspace() or char == "*":
            break
        else:
            visible.append(char)
    for match in TOKEN.finditer("".join(visible)):
        # A literal's type prefix, e.g. п'ТЕКСТ' or в'777', is not a label.
        if text[match.end():match.end() + 1] == "'":
            continue
        yield match.group(), match.start() + 1


def read_labels(source):
    labels = {}
    references = []
    for number, line in enumerate(source.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("*"):
            continue
        # Indentation distinguishes an empty label field from a declaration.
        fields = line.split(None, 2 if not line[0].isspace() else 1)
        if line[0].isspace():
            name = None
            opcode = fields[0]
            operand = fields[1] if len(fields) > 1 else ""
        else:
            if len(fields) < 2:
                # A standalone card cannot declare a КОНД label.
                continue
            name, opcode = fields[:2]
            operand = fields[2] if len(fields) > 2 else ""
        if opcode.upper() in DECLARATIONS:
            continue
        if name is not None and opcode.upper() == "КОНД" and name[0].isalpha():
            if name in labels:
                raise ValueError(f"строка {number}: повторная метка {name}")
            labels[name] = Label(name, number)
        for token, column in operand_tokens(operand):
            references.append((token, (number, column)))

    for name, position in references:
        if name in labels and labels[name].first is None:
            labels[name].first = position
    return list(labels.values())


def ordered_ranges(labels):
    """Yield runs of forward references; ineligible constants break a run."""
    run = []
    for label in labels:
        if label.first is None or label.first[0] >= label.line:
            if run:
                yield run
                run = []
            continue
        if run and label.first <= run[-1].first:
            yield run
            run = []
        run.append(label)
    if run:
        yield run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="исходный файл .be в UTF-8")
    parser.add_argument("--min-labels", type=int, default=2,
                        help="минимальная длина диапазона (по умолчанию 2)")
    parser.add_argument("--details", action="store_true",
                        help="показать объявление и первую ссылку каждой метки")
    args = parser.parse_args()
    if args.min_labels < 1:
        parser.error("--min-labels должен быть положительным")
    try:
        labels = read_labels(args.file.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f"{args.file}: {error}\n")
    ranges = [run for run in ordered_ranges(labels)
              if len(run) >= args.min_labels]
    for run in ranges:
        first, last = run[0], run[-1]
        print(f"{first.name} .. {last.name}: {len(run)} меток; "
              f"объявления {first.line}–{last.line}; "
              f"первые ссылки {first.first[0]}–{last.first[0]}")
        if args.details:
            for label in run:
                print(f"  {label.name}\tобъявление {label.line}\t"
                      f"первая ссылка {label.first[0]} "
                      f"(позиция в операнде {label.first[1]})")
    if not ranges:
        print("Диапазоны не найдены.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
