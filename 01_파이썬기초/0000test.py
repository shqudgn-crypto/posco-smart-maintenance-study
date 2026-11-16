import time
import keyboard
import pydirectinput

# ==================== [사용자 설정 영역] ====================
FAST_INTERVAL = 0.001  # 초고속 클릭 간격 (최대 성능)
FAST_DURATION = 10.0  # 초고속으로 클릭할 지속 시간 (초)

NORMAL_INTERVAL = 0.3  # 보통 속도 클릭 간격
NORMAL_DURATION = 0.5  # 보통 속도로 클릭할 지속 시간 (초)

CLICK_HOLD_TIME = 0.03  # 마우스를 누르고 있는 시간
HOTKEY_STOP = "esc"  # 긴급 정지 키
# ==========================================================

pydirectinput.PAUSE = 0.01

print("=" * 50)
print("변칙 패턴(속도 주기 변화) 오토클리커 준비 완료")
print(f" - 패턴: {FAST_DURATION}초 고속클릭 ➔ {NORMAL_DURATION}초 보통클릭 반복")
print(f" - 중지: [{HOTKEY_STOP.upper()}] 키")
print("=" * 50)
print("게임 창을 클릭해 활성화하세요. 3초 뒤 시작합니다:")

for i in range(3, 0, -1):
  print(f"{i}...")
  time.sleep(1)

print("\n변칙 오토클릭 시작!")

total_click_count = 0
start_time = time.time()  # 프로그램 시작 시간 기록

try:
  while True:
    # 1. 긴급 정지 확인
    if keyboard.is_pressed(HOTKEY_STOP):
      raise KeyboardInterrupt

    # ----------------------------------------------------
    # [페이즈 1] 초고속 클릭 구간
    # ----------------------------------------------------
    print(f"\n[⚡ 고속 페이즈] {FAST_DURATION}초 동안 빠르게 연타합니다!")
    phase_end_time = time.time() + FAST_DURATION

    while time.time() < phase_end_time:
      if keyboard.is_pressed(HOTKEY_STOP):
        raise KeyboardInterrupt

      pydirectinput.mouseDown()
      time.sleep(CLICK_HOLD_TIME)
      pydirectinput.mouseUp()
      total_click_count += 1
      time.sleep(FAST_INTERVAL)

    # ----------------------------------------------------
    # [페이즈 2] 휴식 페이즈 (현재까지의 가동 시간 및 클릭 수 함께 출력)
    # ----------------------------------------------------
    elapsed_total = int(time.time() - start_time)
    mins, secs = divmod(elapsed_total, 60)

    print(
        f"[☕ 휴식 페이즈] 가동 시간: {mins}분 {secs}초 | 누적 클릭:"
        f" {total_click_count:,}회"
    )
    phase_end_time = time.time() + NORMAL_DURATION

    while time.time() < phase_end_time:
      if keyboard.is_pressed(HOTKEY_STOP):
        raise KeyboardInterrupt

      pydirectinput.mouseDown()
      time.sleep(CLICK_HOLD_TIME)
      pydirectinput.mouseUp()
      total_click_count += 1
      time.sleep(NORMAL_INTERVAL)

except (KeyboardInterrupt, Exception) as e:
  # 종료 시 총 가동 시간 및 누적 클릭 수 최종 요약 출력
  elapsed_total = time.time() - start_time
  mins, secs = divmod(int(elapsed_total), 60)
  print(f"\n" + "=" * 50)
  print(f"[종료] 오토클리커가 중단되었습니다.")
  print(f" - 총 가동 시간: {mins}분 {secs}초")
  print(f" - 총 누적 클릭 수: {total_click_count:,}회")
  print("=" * 50)