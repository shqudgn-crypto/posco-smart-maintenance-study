import time
import keyboard
import pydirectinput

# ==================== [사용자 설정 영역] ====================
FAST_INTERVAL = 0.001       # 초고속 클릭 간격 (최대 성능)
FAST_DURATION = 10.0        # 초고속으로 클릭할 지속 시간 (보통 클릭이 꺼져 있으면 자동 무시됨)

# ▼ 아래 두 줄 앞에 '#'을 붙이면 [무한 연속 고속 모드], '#'을 지우면 [고속+휴식 반복 모드]가 됩니다.
#NORMAL_INTERVAL = 0.3      # 보통 속도 클릭 간격
#NORMAL_DURATION = 0.5      # 보통 속도로 클릭할 지속 시간 (초)

CLICK_HOLD_TIME = 0.03      # 마우스를 누르고 있는 시간

DEFAULT_RUN_MINUTES = 180   # 기본 작동 시간 (180분 = 3시간, 0이면 무제한)
ALLOW_RUNTIME_INPUT = True  # True: 실행 시 분 단위 입력 가능 / False: 기본값 사용
STATUS_LOG_INTERVAL = 60.0  # 경과/남은 시간 터미널 출력 주기 (초 단위, 예: 10 = 10초마다)

HOTKEY_TOGGLE = "f6"        # 클릭 일시정지 / 재개 토글 키
HOTKEY_STOP = "esc"         # 긴급 정지(프로그램 완전 종료) 키
# ==========================================================

pydirectinput.PAUSE = 0.01
pydirectinput.FAILSAFE = False

# 보통 속도 설정의 주석(#) 여부에 따라 모드 자동 결정
USE_NORMAL_PHASE = ("NORMAL_INTERVAL" in globals()) and ("NORMAL_DURATION" in globals())

active = True
last_toggle_time = 0.0
toggle_debounce = 0.25      # 키 중복 입력 방지(초)
last_status_log_time = 0.0  # 마지막 타이머 현황 출력 시각
total_click_count = 0


class TimerExpired(Exception):
    pass


def format_hms(seconds: float) -> str:
    sec_int = max(0, int(seconds))
    hrs, rem = divmod(sec_int, 3600)
    mins, secs = divmod(rem, 60)
    if hrs > 0:
        return f"{hrs}시간 {mins}분 {secs}초"
    return f"{mins}분 {secs}초"


def get_run_seconds() -> float:
    run_sec = DEFAULT_RUN_MINUTES * 60.0
    if ALLOW_RUNTIME_INPUT:
        try:
            raw = input(f"작동 시간을 분 단위로 입력하세요 (기본 {DEFAULT_RUN_MINUTES}분, 0=무제한, Enter=기본값): ").strip()
            if raw:
                val = float(raw)
                run_sec = 0.0 if val <= 0 else val * 60.0
        except ValueError:
            print("[안내] 숫자가 아닌 입력이라 기본값으로 진행합니다.")
    return run_sec


def is_time_expired(start_ts: float, limit_sec: float) -> bool:
    if limit_sec <= 0:
        return False
    return (time.time() - start_ts) >= limit_sec


def log_timer_status(start_ts: float, limit_sec: float, force: bool = False) -> None:
    """설정된 주기(STATUS_LOG_INTERVAL)마다 경과 시간과 남은 시간을 출력합니다."""
    global last_status_log_time
    now = time.time()
    interval = max(1.0, float(STATUS_LOG_INTERVAL))

    if not force and (now - last_status_log_time) < interval:
        return

    last_status_log_time = now
    elapsed = now - start_ts
    state_label = "ON(작동중)" if active else "OFF(일시정지)"

    if limit_sec > 0:
        remaining = max(0.0, limit_sec - elapsed)
        print(
            f"[⏳ 타이머 현황] 경과: {format_hms(elapsed)} | "
            f"남은 시간: {format_hms(remaining)} | "
            f"상태: {state_label} | 클릭: {total_click_count:,}회"
        )
    else:
        print(
            f"[⏳ 타이머 현황] 경과: {format_hms(elapsed)} | "
            f"제한: 무제한 | 상태: {state_label} | 클릭: {total_click_count:,}회"
        )


def check_controls(start_ts: float, limit_sec: float) -> None:
    """제한 시간 만료, 긴급 정지, 토글, 주기적 타이머 출력을 처리합니다."""
    global active, last_toggle_time

    if is_time_expired(start_ts, limit_sec):
        raise TimerExpired

    if keyboard.is_pressed(HOTKEY_STOP):
        raise KeyboardInterrupt

    now = time.time()
    if keyboard.is_pressed(HOTKEY_TOGGLE) and (now - last_toggle_time) >= toggle_debounce:
        last_toggle_time = now
        active = not active
        elapsed_now = now - start_ts
        state_str = "▶ 재개 (ON)" if active else "⏸ 일시정지 (OFF)"
        if limit_sec > 0:
            rem_str = f" | 남은 시간: {format_hms(max(0.0, limit_sec - elapsed_now))}"
        else:
            rem_str = " | 제한: 무제한"
        print(f"\n[토글] 클릭 상태: {state_str} (경과: {format_hms(elapsed_now)}{rem_str})")

    log_timer_status(start_ts, limit_sec, force=False)


def perform_single_click(hold_time: float, interval: float, start_ts: float, limit_sec: float) -> None:
    global total_click_count
    while True:
        check_controls(start_ts, limit_sec)
        if active:
            break
        time.sleep(0.05)

    pydirectinput.mouseDown()
    time.sleep(hold_time)
    pydirectinput.mouseUp()
    total_click_count += 1

    if interval > 0:
        end_sleep = time.time() + interval
        while time.time() < end_sleep:
            check_controls(start_ts, limit_sec)
            if not active:
                break
            time.sleep(min(0.005, end_sleep - time.time()))


run_seconds = get_run_seconds()

print("=" * 60)
if USE_NORMAL_PHASE:
    print("변칙 패턴(속도 주기 변화) 오토클리커 준비 완료")
    print(f" - 패턴: {FAST_DURATION}초 고속클릭 ➔ {NORMAL_DURATION}초 보통클릭 반복")
else:
    print("단일 연속 고속 모드(지속 시간 제한 없음) 오토클리커 준비 완료")
    print(f" - 패턴: [{HOTKEY_STOP.upper()}] 또는 타이머 종료 시까지 연속 초고속 클릭")

if run_seconds > 0:
    print(f" - 설정 작동 시간: {format_hms(run_seconds)}")
else:
    print(" - 설정 작동 시간: 무제한")

print(f" - 현황 출력 주기: {STATUS_LOG_INTERVAL:.0f}초마다")
print(f" - 켜기/끄기 토글: [{HOTKEY_TOGGLE.upper()}] 키 | 긴급 정지: [{HOTKEY_STOP.upper()}] 키")
print("=" * 60)
print("게임 창을 클릭해 활성화하세요. 3초 뒤 시작합니다:")

for i in range(3, 0, -1):
    print(f"{i}...")
    time.sleep(1)

start_time = time.time()
last_status_log_time = start_time

print("\n[⏱ 시간 타이머가 시작되었습니다!]")
if run_seconds > 0:
    end_clock_str = time.strftime("%H:%M:%S", time.localtime(start_time + run_seconds))
    print(f" - 목표 시간: {format_hms(run_seconds)} (종료 예정 시각: {end_clock_str})")
else:
    print(" - 목표 시간: 무제한 (수동 정지 전까지 계속)")
print("오토클릭 시작!\n")

stop_reason = "중단됨"

try:
    if USE_NORMAL_PHASE:
        # [모드 A] 보통 클릭이 켜져 있을 때: 고속(FAST_DURATION) <-> 보통(NORMAL_DURATION) 반복
        while True:
            check_controls(start_time, run_seconds)

            # 1. 초고속 페이즈
            elapsed_total = int(time.time() - start_time)
            mins, secs = divmod(elapsed_total, 60)
            print(f"\n[⚡ 고속 페이즈] {FAST_DURATION}초 연타 | 가동: {mins}분 {secs}초 | 누적: {total_click_count:,}회")

            phase_end_time = time.time() + FAST_DURATION
            while time.time() < phase_end_time:
                perform_single_click(CLICK_HOLD_TIME, FAST_INTERVAL, start_time, run_seconds)

            # 2. 휴식(보통 속도) 페이즈
            elapsed_total = int(time.time() - start_time)
            mins, secs = divmod(elapsed_total, 60)
            print(f"[☕ 휴식 페이즈] 가동 시간: {mins}분 {secs}초 | 누적 클릭: {total_click_count:,}회")

            phase_end_time = time.time() + NORMAL_DURATION
            while time.time() < phase_end_time:
                perform_single_click(CLICK_HOLD_TIME, NORMAL_INTERVAL, start_time, run_seconds)
    else:
        # [모드 B] 보통 클릭이 주석 처리되어 꺼져 있을 때: FAST_DURATION 무시하고 연속 초고속 클릭
        print("[⚡ 연속 고속 모드] 중단 없이 계속 연타합니다...")
        while True:
            perform_single_click(CLICK_HOLD_TIME, FAST_INTERVAL, start_time, run_seconds)

except TimerExpired:
    stop_reason = f"설정 시간({format_hms(run_seconds)}) 경과로 자동 정지"
except (KeyboardInterrupt, Exception):
    stop_reason = "사용자 중단 또는 예외 발생으로 종료"

elapsed_total = time.time() - start_time
mins, secs = divmod(int(elapsed_total), 60)
print("\n" + "=" * 60)
print(f"[종료] {stop_reason}")
print(f" - 총 가동 시간: {format_hms(elapsed_total)}")
print(f" - 총 누적 클릭 수: {total_click_count:,}회")
print("=" * 60)