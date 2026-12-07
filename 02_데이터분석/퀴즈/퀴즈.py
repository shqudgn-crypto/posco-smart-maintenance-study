# =============================================
# 데이터분석 01~06 단원 이해도 퀴즈
# =============================================
# 실행: VS Code 에서 이 파일을 열고 오른쪽 위 ▶ 버튼. 아래 터미널에서 번호를 입력하며 풂.
# 문제는 같은 폴더의 문제/01.json ~ 06.json 에 있음 (단원별 5문제).
# 푼 결과는 기록.csv 에 쌓여서, "내 기록 보기" 로 점수가 오르는지 확인할 수 있음.

import csv
import json
import os
import random
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
Q_DIR = os.path.join(HERE, "문제")
LOG = os.path.join(HERE, "기록.csv")
sys.stdout.reconfigure(encoding="utf-8")


def load_units():
    """문제/*.json 을 읽어 단원 목록으로 돌려줌. 형식이 틀리면 어느 파일인지 알려 주고 멈춤."""
    units = []
    for name in sorted(os.listdir(Q_DIR)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(Q_DIR, name), encoding="utf-8") as f:
            u = json.load(f)
        for i, q in enumerate(u["questions"], 1):
            ok = len(q["choices"]) == 4 and q["answer"] in (1, 2, 3, 4)
            assert ok, f"{name} {i}번 문제 형식 오류 (보기 4개, answer 1~4 필요)"
        units.append(u)
    return units


def ask(prompt, allowed):
    """allowed 중 하나가 들어올 때까지 다시 물어봄."""
    while True:
        a = input(prompt).strip().lower()
        if a in allowed:
            return a
        print(f"  {', '.join(allowed)} 중에서 입력해 주세요.")


def grade(pct):
    if pct == 100:
        return "완벽해요. 다음 단원으로 넘어가도 돼요."
    if pct >= 80:
        return "잘 이해했어요. 틀린 문제 위치만 한 번 더 보세요."
    if pct >= 60:
        return "절반 넘게 이해했어요. 아래 복습 위치를 다시 읽고 실행해 보세요."
    return "아직 헷갈리는 부분이 많아요. 파일 맨 위 낱말 사전부터 다시 보고 풀어 보세요."


def run_quiz(units):
    """units 의 문제를 섞어서 내고, 단원별 맞은 개수를 돌려줌. q 입력 시 중간 종료."""
    items = [(u, q) for u in units for q in u["questions"]]
    random.shuffle(items)
    score = {u["unit"]: [0, 0] for u in units}  # 단원 -> [맞은 수, 푼 수]
    wrong = []
    for n, (u, q) in enumerate(items, 1):
        print("\n" + "=" * 60)
        print(f"[{n}/{len(items)}] ({u['unit']}단원) {q['q']}")
        if q.get("code"):
            print("-" * 40)
            print(q["code"])
            print("-" * 40)
        for i, c in enumerate(q["choices"], 1):
            print(f"  {i}) {c}")
        a = ask("정답 번호 (그만하려면 q): ", ["1", "2", "3", "4", "q"])
        if a == "q":
            break
        score[u["unit"]][1] += 1
        if int(a) == q["answer"]:
            score[u["unit"]][0] += 1
            print("  => 정답!")
        else:
            print(f"  => 오답. 정답은 {q['answer']}) {q['choices'][q['answer'] - 1]}")
            wrong.append(f"{u['unit']}단원: {q['where']}")
        print(f"  해설: {q['explain']}")
        print(f"  복습: {q['where']}")
    return score, wrong


def report(units, score, wrong):
    titles = {u["unit"]: u["title"] for u in units}
    print("\n" + "=" * 60)
    print("이해도 결과")
    total_ok = total_n = 0
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    new_file = not os.path.exists(LOG)
    with open(LOG, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["날짜", "단원", "맞은수", "푼수"])
        for unit, (ok, n) in score.items():
            if n == 0:
                continue
            total_ok += ok
            total_n += n
            bar = "#" * ok + "." * (n - ok)
            print(f"  [{bar}] {ok}/{n}  {unit} {titles[unit]}")
            w.writerow([now, unit, ok, n])
    if total_n == 0:
        print("  푼 문제가 없어요.")
        return
    pct = round(total_ok / total_n * 100)
    print(f"\n  전체 {total_ok}/{total_n} = {pct}점")
    print(f"  {grade(pct)}")
    if wrong:
        print("\n  복습할 곳:")
        for w in wrong:
            print(f"   - {w}")


def show_log(units):
    """단원별 첫 기록 / 최근 기록 / 최고 기록을 보여 줌 -> 실력이 늘었는지 확인."""
    if not os.path.exists(LOG):
        print("\n  아직 기록이 없어요. 퀴즈를 먼저 풀어 보세요.")
        return
    with open(LOG, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    print("\n  횟수  첫 기록  최근   최고   단원")
    for u in units:
        mine = [r for r in rows if r["단원"] == u["unit"]]
        if not mine:
            print(f"     -       -      -      -   {u['unit']} {u['title']}")
            continue
        pcts = [round(int(r["맞은수"]) / int(r["푼수"]) * 100) for r in mine]
        print(f"  {len(mine):>3}회  {pcts[0]:>4}점 {pcts[-1]:>4}점 {max(pcts):>4}점  {u['unit']} {u['title']}")


def main():
    units = load_units()
    while True:
        print("\n" + "=" * 60)
        print("데이터분석 이해도 퀴즈")
        for i, u in enumerate(units, 1):
            print(f"  {i}) {u['unit']}단원 {u['title']} ({len(u['questions'])}문제)")
        print("  7) 전체 섞어서 풀기")
        print("  8) 내 기록 보기")
        print("  0) 끝내기")
        menu = [str(i) for i in range(len(units) + 1)] + ["7", "8"]
        c = ask("번호 선택: ", menu)
        if c == "0":
            print("수고했어요!")
            return
        if c == "8":
            show_log(units)
            continue
        picked = units if c == "7" else [units[int(c) - 1]]
        score, wrong = run_quiz(picked)
        report(picked, score, wrong)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):  # Ctrl+C 등으로 중간에 끊어도 오류 화면 없이 끝냄
        print("\n종료했어요.")
