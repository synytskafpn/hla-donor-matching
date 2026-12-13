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
  python main.py --output pairs.csv
  python main.py --analysis --profile kidney
"""


def build_parser():
    """
    Створює парсер і описує всі аргументи програми.
    """
    parser = argparse.ArgumentParser(
        description="Пошук оптимальних пар донор-реципієнт за HLA-алелями.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter)

    parser.add_argument("-p", "--profile",
                        choices=list(WEIGHT_PROFILES.keys()),
                        default="general",
                        help="профіль ваг HLA-локусів залежно від виду трансплантації "
                             "(за замовчуванням: %(default)s)")

    parser.add_argument("-r", "--recipients", type=int, default=300,
                        help="кількість реципієнтів; решта людей стають донорами "
                             "(за замовчуванням: %(default)s)")

    parser.add_argument("-t", "--threshold", type=float, default=60.0,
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

    parser.add_argument("-o", "--output", metavar="FILE",
                        help="зберегти всі знайдені пари у CSV-файл")

    parser.add_argument("--analysis", action="store_true",
                        help="запустити дослідження швидкодії замість пошуку пар; "
                             "враховує --profile, --threshold і --seed, "
                             "графік зберігається в analysis/performance.png")

    return parser


def check_args(parser, args):
    """
    Перевіряє, чи значення аргументів мають сенс.
    parser.error() друкує зрозуміле повідомлення і зупиняє програму.
    """
    if args.recipients <= 0:
        parser.error("--recipients має бути більшим за 0")
    if args.threshold < 0 or args.threshold > 100:
        parser.error("--threshold має бути від 0 до 100")
    if args.top < 0:
        parser.error("--top не може бути від'ємним")
    if args.output and not args.output.endswith(".csv"):
        parser.error("--output має бути шляхом до .csv файлу")
