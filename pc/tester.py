#!/usr/bin/env python3
"""Sterowanie testerem Zhaga.  Wymaga: pip install pyserial

  python tester.py A            scenariusz A (16 V)
  python tester.py B            scenariusz B (24 V)
  python tester.py ALL          oba
  python tester.py ALL --loop   tryb produkcyjny: skanuj numer -> test -> log
Kod wyjścia: 0 = PASS, 1 = FAIL, 2 = błąd testera.
"""
import argparse
import csv
import datetime
import os
import sys
import time

import serial
from serial.tools import list_ports

# Limity [V] - dopasuj do karty katalogowej zasilacza
LIMITS = {"A": (12.0, 20.5), "B": (21.6, 26.4)}
USE_LOAD = True
LOG = "wyniki.csv"


class TesterError(Exception):
    pass


def ask(port, cmd):
    port.write((cmd + "\n").encode())
    reply = port.readline().decode(errors="replace").strip()
    if not reply:
        raise TesterError(f"brak odpowiedzi na: {cmd}")
    return reply


def connect(name=None):
    names = [name] if name else [p.device for p in list_ports.comports()]
    for dev in names:
        try:
            port = serial.Serial(dev, 115200, timeout=3)
        except serial.SerialException:
            continue
        time.sleep(2)  # Nano restartuje się po otwarciu portu
        port.reset_input_buffer()
        try:
            if ask(port, "ID?").startswith("ZHAGA-TESTER"):
                return port
        except TesterError:
            pass
        port.close()
    raise TesterError("nie znaleziono testera (sprawdź kabel / --port)")


def configure(port):
    for ch, (lo, hi) in LIMITS.items():
        if ask(port, f"LIM {ch} {lo} {hi}") != "OK":
            raise TesterError("tester odrzucił limity")
    if ask(port, f"LOAD {int(USE_LOAD)}") != "OK":
        raise TesterError("tester odrzucił ustawienie obciążenia")


def run(port, scenario):
    port.reset_input_buffer()
    reply = ask(port, f"TEST {scenario}")
    results = []
    while True:
        f = reply.split(";")
        if f[0] == "RES" and len(f) == 7:
            results.append(dict(kanal=f[1], v=f[2], vmin=f[3], vmax=f[4], v_obc=f[5], wynik=f[6]))
        elif f[0] == "END":
            return results, f[1] == "PASS"
        else:
            raise TesterError(reply)
        reply = port.readline().decode(errors="replace").strip()
        if not reply:
            raise TesterError("test przerwany (brak danych)")


def log(serial_no, results):
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter=";")
        if new:
            w.writerow(["czas", "numer", "kanal", "V", "Vmin", "Vmax", "V_obciazenie", "wynik"])
        now = datetime.datetime.now().isoformat(timespec="seconds")
        for r in results:
            w.writerow([now, serial_no, *r.values()])


def one_test(port, scenario, serial_no):
    results, ok = run(port, scenario)
    for r in results:
        load = "" if r["v_obc"] == "-1.00" else f", pod obciążeniem {r['v_obc']} V"
        print(f"  {'16V' if r['kanal'] == 'A' else '24V'}: {r['v']} V{load}  {r['wynik']}")
    log(serial_no, results)
    print(">>> PASS <<<" if ok else ">>> FAIL <<<")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario", choices=["A", "B", "ALL"])
    ap.add_argument("--port", help="np. COM3 lub /dev/ttyUSB0")
    ap.add_argument("--serial", default="", help="numer seryjny oprawy")
    ap.add_argument("--loop", action="store_true")
    args = ap.parse_args()
    try:
        port = connect(args.port)
        configure(port)
        if not args.loop:
            return 0 if one_test(port, args.scenario, args.serial) else 1
        while True:
            sn = input("\nNumer oprawy (q = koniec): ").strip()
            if sn.lower() == "q":
                return 0
            if sn:
                one_test(port, args.scenario, sn)
    except (TesterError, serial.SerialException) as e:
        print(f"BŁĄD: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
