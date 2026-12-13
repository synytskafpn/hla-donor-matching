"""
Аргументи командного рядка (argparse) для hla-donor-matching.
"""

import argparse

from src.weights import WEIGHT_PROFILES

EXAMPLES = """
приклади:
  python main.py
  python main.py --profile kidney --recipients 100
  python main.py --threshold 50 --algorithm flow --top 0
  python main.py --analysis --counts 10 50 100
  python main.py --analysis
"""


def build_parser():
    """
    Створює парсер і описує всі аргументи програми.
    """
    parser = argparse.ArgumentParser(
        description="Пошук оптимальних пар донор-реципієнт за HLA-алелями.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    # для запуску основної частини
    parser.add_argument("-p", "--profile",
                        choices=list(WEIGHT_PROFILES.keys()),
                        default="general",
                        help="профіль ваг HLA-локусів залежно від виду трансплантації "
                             "(за замовчуванням: %(default)s)")

    parser.add_argument("-r", "--recipients", type=int, default=300,
                        help="кількість реципієнтів; решта людей стають донорами "
                             "(за замовчуванням: %(default)s)")

    parser.add_argument("-t", "--threshold", type=float, default=50.0,
                        help="мінімальний відсоток схожості, з якого пара допустима "
                             "(за замовчуванням: %(default)s)")

    parser.add_argument("-a", "--algorithm",
                        choices=["hungarian", "flow", "both"],
                        default="both",
                        help="яким алгоритмом шукати пари; both запускає обидва "
                             "(за замовчуванням: %(default)s)")

    parser.add_argument("-s", "--seed", type=int, default=42,
                        help="зерно випадкового поділу; однаковий seed дає однаковий "
                             "поділ (за замовчуванням: %(default)s)")

    parser.add_argument("--top", type=int, default=10,
                        help="скільки пар показати в таблиці; 0 означає всі "
                             "(за замовчуванням: %(default)s)")

    parser.add_argument("--analysis", action="store_true",
                        help="запустити дослідження швидкодії замість пошуку пар")

    parser.add_argument("--visualize", type=int, default=0,
                        help="кількість реципієнтів для візуалізації графа; "
                            "0 — без візуалізації")

    # для запуску дослідження
    parser.add_argument("--counts", type=int, nargs="+", default=[10, 50],
                        help="кількості реципієнтів для дослідження швидкодії")
    return parser


def check_args(parser, args):
    """
    Перевіряє, чи значення аргументів мають сенс.
    parser.error() друкує зрозуміле повідомлення і зупиняє програму.
    """
    if args.recipients <= 0:
        parser.error("--recipients має бути більшим за 0")
    if not 0 <= args.threshold <= 100:
        parser.error("--threshold має бути від 0 до 100")
    if args.top < 0:
        parser.error("--top не може бути від'ємним")
    if args.visualize < 0 or args.visualize > args.recipients:
        parser.error("--visualize має бути від 0 до кількості реципієнтів")
    for count in args.counts:
        if count <= 0:
            parser.error("усі значення --counts мають бути більшими за 0")


def check_recipient_limit(parser, args, people_count):
    """
    Перевіряє, чи вистачає людей у датасеті.
    Реципієнтів може бути не більше половини людей,
    щоб донорів було щонайменше стільки ж.
    """
    max_recipients = people_count // 2
    if args.analysis:
        for count in args.counts:
            if count > max_recipients:
                parser.error(f"--counts: значення {count} завелике, "
                             f"максимум {max_recipients}")
    elif args.recipients > max_recipients:
        parser.error(f"--recipients: максимум {max_recipients} "
                     f"(у датасеті {people_count} людей)")
