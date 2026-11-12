#!/usr/bin/env python3
"""Create paired disbesm6 listings and diffs for verify.pl's G/S zone dumps."""

import argparse
import difflib
from pathlib import Path
import re
import subprocess
import sys


PAIR = re.compile(r"([GS])([0-7]{4}-L[1-9][0-9]*)$")
PLACEMENT = re.compile(
    r"наз\s+([0-7]+)\^зонгп\s+\d{2}([0-7]{4})\s+([1-9][0-9]*)", re.I)


def octal(text):
    if not re.fullmatch(r"[0-7]+", text):
        raise argparse.ArgumentTypeError("ожидается восьмеричное число")
    value = int(text, 8)
    if value >= 0o100000:
        raise argparse.ArgumentTypeError("адрес должен быть меньше 100000")
    return value


def disassemble(path, origin, entries):
    command = ['disbesm6', '-b', f'-a{origin:o}']
    command += [f'-e{entry:o}' for entry in sorted({origin, *entries})]
    result = subprocess.run(command + [str(path)], capture_output=True)
    if result.returncode:
        raise ValueError(f"{path}: disbesm6: " + result.stderr.decode('utf-8', errors='replace').strip())
    # Only the input path differs in the metadata of otherwise identical dumps.
    return ''.join(line for line in result.stdout.decode('utf-8').splitlines(keepends=True)
                   if not line.lstrip().startswith('File:'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pairs', nargs='*', help='например, 0401-L1; без аргументов — все пары')
    parser.add_argument('--dump-dir', type=Path, default=Path('build/dump'))
    parser.add_argument('-o', '--output-dir', type=Path, default=Path('build/dis'))
    parser.add_argument('--rvs', type=Path, default=Path('rvs.src'))
    parser.add_argument('-a', '--origin', type=octal, help='общий адрес загрузки вместо НАЗ из rvs.src')
    parser.add_argument('-e', '--entry', type=octal, action='append', default=[],
                        help='дополнительная точка входа, восьмеричная; можно повторять')
    args = parser.parse_args()
    try:
        if not args.dump_dir.is_dir():
            raise ValueError(f'нет каталога {args.dump_dir}')
        origins = {}
        if args.origin is None:
            for line in args.rvs.read_text(encoding='utf-8').splitlines():
                if line.lstrip().startswith('#'):
                    continue
                for address, zone, length in PLACEMENT.findall(line):
                    origins[f'{zone}-L{length}'] = int(address, 8)
        pairs = sorted(set(args.pairs)) if args.pairs else sorted({
            match[2] for path in args.dump_dir.iterdir()
            if (match := PAIR.fullmatch(path.name)) and path.is_file()})
        if not pairs:
            raise ValueError('дампы G/S не найдены')
        args.output_dir.mkdir(parents=True, exist_ok=True)
        errors = differences = completed = 0
        for pair in pairs:
            try:
                if not PAIR.fullmatch('G' + pair):
                    raise ValueError(f'неверное имя пары: {pair}')
                origin = args.origin if args.origin is not None else origins.get(pair)
                if origin is None:
                    raise ValueError(f'{pair}: нет НАЗ в {args.rvs}; укажите --origin')
                expected = int(pair.split('-L')[1]) * 6144
                if origin + expected // 6 > 0o100000:
                    raise ValueError(f'{pair}: дамп не помещается в адресное пространство')
                inputs = [args.dump_dir / (side + pair) for side in 'GS']
                for path in inputs:
                    if path.stat().st_size != expected:
                        raise ValueError(f'{path}: ожидалось {expected} байт, получено {path.stat().st_size}')
                binary_differs = inputs[0].read_bytes() != inputs[1].read_bytes()
                listings = [disassemble(path, origin, args.entry) for path in inputs]
                outputs = [args.output_dir / (path.name + '.dis') for path in inputs]
                diff = ''.join(difflib.unified_diff(
                    listings[0].splitlines(keepends=True), listings[1].splitlines(keepends=True),
                    fromfile=outputs[0].name, tofile=outputs[1].name))
                for path, listing in zip(outputs, listings):
                    path.write_text(listing, encoding='utf-8')
                (args.output_dir / (pair + '.diff')).write_text(diff, encoding='utf-8')
                completed += 1
                differences += binary_differs
                status = 'дампы различаются' if binary_differs else 'дампы совпадают'
                status += '; листинги различаются' if diff else '; листинги совпадают'
                print(f'{pair}: НАЗ {origin:05o}; {status}')
            except (OSError, UnicodeError, ValueError) as error:
                errors += 1
                print(error, file=sys.stderr)
        print(f'Пар: {completed}; с различиями дампов: {differences}; ошибок: {errors}. Каталог: {args.output_dir}')
        return int(bool(errors))
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    sys.exit(main())
