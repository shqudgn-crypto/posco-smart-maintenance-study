import time
import keyboard
import pydirectinput

# ==================== [사용자 설정 영역] ====================
FAST_INTERVAL = 0.001  # 초고속 클릭 간격 (최대 성능)
FAST_DURATION = 10.0   # 초고속으로 클릭할 지속 시간 (보통 클릭이 꺼져 있으면 자동 무시됨)

# ▼ 아래 두 줄 앞에 '#'을 붙이면 [무한 연속 고속 모드], '#'을 지우면 [고속+휴식 반복 모드]가 됩니다.
#NORMAL_INTERVAL = 0.3  # 보통 속도 클릭 간격
#NORMAL_DURATION = 0.5  # 보통 속도로 클릭할 지속 시간 (초)

CLICK_HOLD_TIME = 0.03 # 마우스를 누르고 있는 시간
HOTKEY_STOP = "esc"    # 긴급 정지 키
# ==========================================================

pydirectinput.PAUSE = 0.01

# 보통 속도 설정의 주석(#) 여부에 따라 모드 자동 결정
USE_NORMAL_PHASE = ("NORMAL_INTERVAL" in globals()) and ("NORMAL_DURATION" in globals())

print("=" * 50)
if USE_NORMAL_PHASE:
    print("변칙 패턴(속도 주기 변화) 오토클리커 준비 완료")
    print(f" - 패턴: {FAST_DURATION}초 고속클릭 ➔ {NORMAL_DURATION}초 보통클릭 반복")
else:
    print("단일 연속 고속 모드(지속 시간 제한 없음) 오토클리커 준비 완료")
    print(f" - 패턴: [{HOTKEY_STOP.upper()}] 키를 누를 때까지 중단 없이 연속 초고속 클릭")
print(f" - 중지: [{HOTKEY_STOP.upper()}] 키")
print("=" * 50)
print("게임 창을 클릭해 활성화하세요. 3초 뒤 시작합니다:")

for i in range(3, 0, -1):
    print(f"{i}...")
    time.sleep(1)

print("\n오토클릭 시작!")

total_click_count = 0
start_time = time.time()

try:
    if USE_NORMAL_PHASE:
        # [모드 A] 보통 클릭이 켜져 있을 때: 고속(FAST_DURATION) <-> 보통(NORMAL_DURATION) 반복
        while True:
            if keyboard.is_pressed(HOTKEY_STOP):
                raise KeyboardInterrupt

            # 1. 초고속 페이즈
            elapsed_total = int(time.time() - start_time)
            mins, secs = divmod(elapsed_total, 60)
            print(f"\n[⚡ 고속 페이즈] {FAST_DURATION}초 연타 | 가동: {mins}분 {secs}초 | 누적: {total_click_count:,}회")
            
            phase_end_time = time.time() + FAST_DURATION
            while time.time() < phase_end_time:
                if keyboard.is_pressed(HOTKEY_STOP):
                    raise KeyboardInterrupt

                pydirectinput.mouseDown()
                time.sleep(CLICK_HOLD_TIME)
                pydirectinput.mouseUp()
                total_click_count += 1
                time.sleep(FAST_INTERVAL)

            # 2. 휴식(보통 속도) 페이즈
            elapsed_total = int(time.time() - start_time)
            mins, secs = divmod(elapsed_total, 60)
            print(f"[☕ 휴식 페이즈] 가동 시간: {mins}분 {secs}초 | 누적 클릭: {total_click_count:,}회")
            
            phase_end_time = time.time() + NORMAL_DURATION
            while time.time() < phase_end_time:
                if keyboard.is_pressed(HOTKEY_STOP):
                    raise KeyboardInterrupt

                pydirectinput.mouseDown()
                time.sleep(CLICK_HOLD_TIME)
                pydirectinput.mouseUp()
                total_click_count += 1
                time.sleep(NORMAL_INTERVAL)
    else:
        # [모드 B] 보통 클릭이 주석 처리되어 꺼져 있을 때: FAST_DURATION 무시하고 연속 초고속 클릭
        print("\n[⚡ 연속 고속 모드] 중단 없이 계속 연타합니다...")
        while True:
            if keyboard.is_pressed(HOTKEY_STOP):
                raise KeyboardInterrupt

            pydirectinput.mouseDown()
            time.sleep(CLICK_HOLD_TIME)
            pydirectinput.mouseUp()
            total_click_count += 1
            time.sleep(FAST_INTERVAL)

except (KeyboardInterrupt, Exception):
    elapsed_total = time.time() - start_time
    mins, secs = divmod(int(elapsed_total), 60)
    print("\n" + "=" * 50)
    print("[종료] 오토클리커가 중단되었습니다.")
    print(f" - 총 가동 시간: {mins}분 {secs}초")
    print(f" - 총 누적 클릭 수: {total_click_count:,}회")
    print("=" * 50)