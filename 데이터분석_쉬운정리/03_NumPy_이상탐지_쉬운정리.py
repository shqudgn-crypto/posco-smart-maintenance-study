# ============================================================
# 03. NumPy 센서 데이터와 이상치 찾기  (교재 11단원) — 쉬운정리 (5단계)
# ============================================================
# 이 단원 한 줄: 센서 CSV를 읽고, 빈 칸(nan)을 다루고, 자를 맞춘 뒤, 숫자로 이상한 값(이상치)을 찾아요.
#
# 1단계. 파일 읽고 합치기   — 열 이름, BOM, loadtxt, column_stack, axis, vstack/hstack, 길이 오류
# 2단계. 빈 칸(nan) 다루기  — loadtxt 멈춤, genfromtxt, nan 함정 둘, isnan, nanmean, 평균 나누는 수
# 실습: 1개 (2단계 뒤 - 실습 ①)
# 3단계. 센서 자 맞추기     — 자가 다른 함정, status, 정규화, clip, 평균과 차이, std, Z점수
# 4단계. Z점수로 이상 찾기  — 3시그마, argmax, nan 판정 못 함, 숨는 이상치(함정), 반복, 임계값, IQR
# 5단계. 흐름과 여러 센서   — 이동평균, 차분, Z점수표, 센서 투표, 채점, 가장 수상한 시점, 속도
# 실습: 1개 (5단계 뒤 - 실습 ②) + 따라 해 보기 2문제
#
# 함정 다섯 (다섯 다 에러 없이 끝까지 돌아가서 더 무서워요)
#   함정 1 (2-3) nan 하나가 섞이면 평균 같은 값이 전부 nan
#   함정 2 (2-4, 2-6) nan 은 == 로 못 찾고, 조건으로 세면 조용히 빠져요
#   함정 3 (3-1) 센서마다 자가 달라서 같은 기준이면 진동은 하나도 안 걸려요
#   함정 4 (4-5) 이상한 값이 표준편차를 키워서 자기를 숨겨요  <- 이 단원에서 제일 중요해요
#   함정 5 (5-3) 이동평균을 쓰면 급변이 뭉개져요
#
# 데이터 (이 파일 옆 data 폴더, 일부러 20줄로 작게 만들었어요)
#   03_다이캐스팅_작은.csv  열 이름 한글, 빈 칸 없음, 사이클타임이 20 근처인데 몇 개가 크게 튀어요
#   03_유압쿨러_작은.csv    열 이름 영어, 진동 칸에 빈 칸 3개, 마지막 3줄이 고장이에요
#
# 실행: 이 폴더에서  python 03_NumPy_이상탐지_쉬운정리.py      (필요한 것: numpy)
# ============================================================

import numpy as np          # numpy 계산 도구를 np 라는 이름으로 가져와요
import os                   # 파일 주소를 다루는 도구
import time                 # 시간을 재는 도구 (5-13에서 써요)

np.set_printoptions(precision=2, suppress=True)   # 화면에 소수는 2자리까지만 보여요 (값은 그대로예요)

folder = os.path.dirname(os.path.abspath(__file__))              # 이 파일이 있는 폴더
die_path = os.path.join(folder, "data", "03_다이캐스팅_작은.csv")  # 다이캐스팅 CSV 주소
cooler_path = os.path.join(folder, "data", "03_유압쿨러_작은.csv")  # 유압쿨러 CSV 주소


# ############################################################
# 1단계. 파일 읽고 합치기
# ############################################################
print("\n\n" + "=" * 60 + "\n  " + '1단계. 파일 읽고 합치기' + "\n" + "=" * 60)  # (터미널 구분선)

# ------------------------------------------------------------
# 1-1. CSV 첫 줄은 열 이름이에요
# ------------------------------------------------------------
print("\n--- " + '1-1. CSV 첫 줄은 열 이름이에요' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: CSV 는 숫자 표를 글자로 적은 파일이고 칸은 쉼표(,)로 나뉘어요. 맨 윗줄은 숫자가 아니라 열 이름(헤더)이에요.
# 예시: 출석부 맨 윗줄 "번호,이름,점수" 는 제목이라, 점수를 더할 때는 빼야 해요.
header_text = "번호,이름,점수"       # 글자 한 줄
columns = header_text.split(",")    # split 은 쉼표 기준으로 잘라 목록으로 만들어요
print(columns)
# 화면: ['번호', '이름', '점수']

# 예시: 다이캐스팅(쇳물을 틀에 부어 부품 만드는 공정) 파일의 첫 줄을 읽어요.
die_file = open(die_path, encoding="utf-8-sig")   # 파일을 열어요 (한글이 안 깨지게 utf-8-sig, 1-2에서 풀어요)
header = die_file.readline().strip()              # 첫 줄만 읽고, strip 으로 줄바꿈 글자를 지워요
die_file.close()                                  # 다 읽었으면 닫아요
print("다이캐스팅 열 이름:", header)
# 화면: 다이캐스팅 열 이름: 시점,사이클타임,실린더압력,주조압력,형체력

cooler_file = open(cooler_path, encoding="utf-8-sig")   # 유압쿨러(기름으로 기계를 식히는 장치) 파일도 읽어요
cooler_line = cooler_file.readline().strip()
cooler_file.close()
cooler_names = cooler_line.split(",")                   # 쉼표로 쪼개 목록으로
print("유압쿨러 열 이름:", cooler_names)
# 화면: 유압쿨러 열 이름: ['cycle', 'oil_temperature', 'vibration', 'cooling_efficiency', 'cooling_power', 'status']
# 한쪽은 한글, 한쪽은 영어예요. 현장 파일도 이렇게 섞여 와요. 열 이름은 바꾸지 말고 원본 그대로 두세요.

# ------------------------------------------------------------
# 1-2. 눈에 안 보이는 글자(BOM)와 utf-8-sig
# ------------------------------------------------------------
print("\n--- " + '1-2. 눈에 안 보이는 글자(BOM)와 utf-8-sig' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 엑셀에서 "CSV UTF-8" 로 저장하면 파일 맨 앞에 안 보이는 글자 BOM(Byte Order Mark)이 붙어요.
#       encoding="utf-8-sig" 로 열면 떼고 읽어요. BOM 이 없는 파일도 그대로 읽으니 항상 이렇게 읽는 게 안전해요.
# 예시: "cycle" 과 " cycle"(앞에 공백 하나)은 비슷해 보여도 컴퓨터는 다른 글자로 봐요.
name_a = "cycle"
name_b = " cycle"            # 앞에 공백이 하나 붙은 글자
print(name_a == name_b)      # == 는 "같나?" 라고 묻는 기호예요
# 화면: False

cooler_file = open(cooler_path, encoding="utf-8")         # BOM 을 안 떼는 방법
first_line = cooler_file.readline().strip()
cooler_file.close()
first_cell = first_line.split(",")[0]                     # [0] 은 맨 첫 칸 (칸 번호는 0부터)
shown = repr(first_cell)                                  # repr 은 안 보이는 글자까지 그대로 보여 줘요
print("utf-8 로 읽은 첫 칸:", shown)
print("글자 수:", len(first_cell))
# 화면: utf-8 로 읽은 첫 칸: '\ufeffcycle'
# 화면: 글자 수: 6

cooler_file = open(cooler_path, encoding="utf-8-sig")     # BOM 을 떼고 읽는 방법 (나머지 줄은 똑같아요)
first_line = cooler_file.readline().strip()
cooler_file.close()
first_cell = first_line.split(",")[0]
shown = repr(first_cell)
print("utf-8-sig 로 읽은 첫 칸:", shown)
print("글자 수:", len(first_cell))
# 화면: utf-8-sig 로 읽은 첫 칸: 'cycle'
# 화면: 글자 수: 5
# 안 보이던 BOM 이 떨어져서 글자 수가 6 에서 5 로 줄었어요.

# ------------------------------------------------------------
# 1-3. 숫자 열 하나씩 읽기 (np.loadtxt)
# ------------------------------------------------------------
print("\n--- " + '1-3. 숫자 열 하나씩 읽기 (np.loadtxt)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: np.loadtxt 는 CSV 의 숫자를 numpy 상자(배열)로 읽어요. 괄호 안 옵션으로 읽는 방법을 알려요.
#       delimiter=","(칸 구분은 쉼표) / skiprows=1(첫 줄 건너뛰기) / usecols=1(1번 칸만, 0부터 셈)
# 예시: 출석부에서 점수 칸만 뽑아 숫자 상자로 만들어요. (파일 대신 글자 목록으로 연습해요)
lines = ["이름,점수", "1,70", "2,80", "3,90"]                           # 첫 줄은 제목
scores = np.loadtxt(lines, delimiter=",", skiprows=1, usecols=1)        # 제목 건너뛰고 1번 칸(점수)만
print(scores)
# 화면: [70. 80. 90.]

# 예시: 다이캐스팅에서 시점(0번 칸)과 사이클타임(1번 칸, 부품 하나 만드는 시간)을 읽어요.
tick = np.loadtxt(die_path, delimiter=",", skiprows=1, usecols=0, dtype=int, encoding="utf-8-sig")  # dtype=int 는 정수로 읽기
cycle_time = np.loadtxt(die_path, delimiter=",", skiprows=1, usecols=1, encoding="utf-8-sig")
print("시점:", tick)
print("사이클타임:", cycle_time)
print("모양:", cycle_time.shape)          # shape 는 상자 크기, (20,) 은 숫자 20개가 한 줄
# 화면: 시점: [ 1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20]
# 화면: 사이클타임: [  20.   21.   20.   19.   20.   21.   20.   22.   20.   21.   20.   19.
# 화면:    20.   60.   20.   21.   20.  700.   20. 1500.]
# 화면: 모양: (20,)

# 나머지 세 센서도 읽어요. 바뀐 건 usecols 숫자(2, 3, 4)뿐이에요.
cylinder_pressure = np.loadtxt(die_path, delimiter=",", skiprows=1, usecols=2, encoding="utf-8-sig")
injection_pressure = np.loadtxt(die_path, delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")
clamping_force = np.loadtxt(die_path, delimiter=",", skiprows=1, usecols=4, encoding="utf-8-sig")
print("실린더압력 앞 3개:", cylinder_pressure[:3])     # [:3] 은 앞에서 3개
print("주조압력 앞 3개:", injection_pressure[:3])
print("형체력 앞 3개:", clamping_force[:3])
# 화면: 실린더압력 앞 3개: [214. 214. 218.]
# 화면: 주조압력 앞 3개: [1037. 1038. 1053.]
# 화면: 형체력 앞 3개: [258. 255. 259.]
# 조심: skiprows=1 을 빼먹으면 열 이름 글자를 숫자로 못 바꿔 에러가 나요. 그러면 skiprows=1 을 떠올리세요.
#   np.loadtxt(die_path, delimiter=",", encoding="utf-8-sig")
#   -> ValueError: could not convert string '시점' to float64 at row 0, column 1.

# ------------------------------------------------------------
# 1-4. 여러 열을 표 한 장으로 합치기 (column_stack)
# ------------------------------------------------------------
print("\n--- " + '1-4. 여러 열을 표 한 장으로 합치기 (column_stack)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: np.column_stack 은 1차원 상자 여러 개를 세로 칸으로 세워 표 한 장(2차원)으로 만들어요. (column=열, stack=쌓기)
# 예시: 달리기 공책과 줄넘기 공책을 한 장짜리 표로 옮기면 세로줄은 종목, 가로줄은 날짜가 돼요.
running = np.array([10, 20, 30])                  # 달리기 3일치
jumping = np.array([1, 2, 3])                     # 줄넘기 3일치
table = np.column_stack([running, jumping])       # 괄호가 두 겹이에요 ([ ] 안에 상자를 담아요)
print(table)
# 화면: [[10  1]
# 화면:  [20  2]
# 화면:  [30  3]]

# 예시: 센서 네 개를 표 한 장으로 합쳐요. shape 는 (줄 수, 칸 수), size 는 숫자 전체 개수예요.
sensors = np.column_stack([cycle_time, cylinder_pressure, injection_pressure, clamping_force])
print("모양:", sensors.shape)
print("전체 개수:", sensors.size)
print("앞 3줄:")
print(sensors[:3])
# 화면: 모양: (20, 4)
# 화면: 전체 개수: 80
# 화면: 앞 3줄:
# 화면: [[  20.  214. 1037.  258.]
# 화면:  [  21.  214. 1038.  255.]
# 화면:  [  20.  218. 1053.  259.]]
# 20줄(시점) 4칸(센서)이고 20 x 4 = 80 이니 하나도 안 빠졌어요. 합친 뒤에는 이렇게 개수를 확인해요.

same = np.array_equal(sensors[:, 0], cycle_time)   # [:, 0] 은 모든 줄의 0번 칸, array_equal 은 "완전히 같나?"
print("0번 칸이 사이클타임과 같나:", same)
# 화면: 0번 칸이 사이클타임과 같나: True

# ------------------------------------------------------------
# 1-5. 열마다 한꺼번에 계산하기 (axis=0)
# ------------------------------------------------------------
print("\n--- " + '1-5. 열마다 한꺼번에 계산하기 (axis=0)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: axis=0 은 "위에서 아래로, 세로줄(열) 하나씩", axis=1 은 "왼쪽에서 오른쪽으로, 가로줄(행) 하나씩"이에요.
# 예시: 두 학생의 국어·수학이 [90, 70], [80, 50] 이면 과목별 평균은 85, 60 이고 학생별 평균은 80, 65 예요.
grades = np.array([[90, 70], [80, 50]])   # 안쪽 [ ] 하나가 학생 한 명
print(grades.mean(axis=0))                # 세로줄마다 = 과목별 평균
print(grades.mean(axis=1))                # 가로줄마다 = 학생별 평균
# 화면: [85. 60.]
# 화면: [80. 65.]

column_average = sensors.mean(axis=0)     # 센서(열)마다 평균
column_max = sensors.max(axis=0)          # 센서(열)마다 최댓값
print("열별 평균:", column_average)
print("열별 최대:", column_max)
# 화면: 열별 평균: [ 130.2   200.   1042.8   256.95]
# 화면: 열별 최대: [1500.  218. 1053.  259.]
# 사이클타임 평균이 130.2 인데 대부분은 20 근처예요. 60, 700, 1500 이 평균을 끌어올렸어요. 4-5에서 이게 문제가 돼요.

# ------------------------------------------------------------
# 1-6. 쌓는 방향 세 가지 (column_stack, vstack, hstack)
# ------------------------------------------------------------
print("\n--- " + '1-6. 쌓는 방향 세 가지 (column_stack, vstack, hstack)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: column_stack 은 세로 칸으로 세워 칸이 늘어난 표, vstack 은 위아래로 쌓아 줄이 늘어난 표(v=vertical),
#       hstack 은 한 줄로 이어 길어진 한 줄(h=horizontal)이에요.
# 예시: 쪽지 두 장을 옆에 붙이면 칸이 둘, 위아래로 붙이면 줄이 둘, 한 줄로 이어 적으면 긴 한 줄이에요.
a = np.array([1, 2, 3])
b = np.array([10, 20, 30])
print(np.column_stack([a, b]))     # 3줄 2칸
print(np.vstack([a, b]))           # 2줄 3칸
print(np.hstack([a, b]))           # 숫자 6개 한 줄
# 화면: [[ 1 10]
# 화면:  [ 2 20]
# 화면:  [ 3 30]]
# 화면: [[ 1  2  3]
# 화면:  [10 20 30]]
# 화면: [ 1  2  3 10 20 30]

shape_column = np.column_stack([a, b]).shape
shape_v = np.vstack([a, b]).shape
shape_h = np.hstack([a, b]).shape
print("column_stack:", shape_column, " vstack:", shape_v, " hstack:", shape_h)
# 화면: column_stack: (3, 2)  vstack: (2, 3)  hstack: (6,)
# (3, 2) 는 3줄 2칸, (6,) 은 한 줄에 6개예요. hstack 은 어디까지가 첫 상자였는지 표시도 안 남아요.

# ------------------------------------------------------------
# 1-7. 잘못 쌓으면 오류 없이 뜻 없는 숫자가 나와요  (함정)
# ------------------------------------------------------------
print("\n--- " + '1-7. 잘못 쌓으면 오류 없이 뜻 없는 숫자가 나와요 (함정)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 센서 네 개를 vstack 하면 (4, 20) 이라 줄이 센서, 칸이 시점이에요. 여기에 axis=0 평균을 내면
#       "시점마다 네 센서를 섞은 평균"이 나와요. 에러는 없는데 뜻이 없는 숫자예요.
# 예시: 키(cm)와 몸무게(kg)를 섞어 평균 내면 (170 + 60) ÷ 2 = 115. 키도 몸무게도 아니에요.
height = 170
weight = 60
mixed = (height + weight) / 2     # 단위가 다른 둘을 섞은 평균
print(mixed)
# 화면: 115.0

stacked = np.vstack([cycle_time, cylinder_pressure, injection_pressure, clamping_force])   # 센서 4개를 줄로 쌓기
mixed_average = stacked.mean(axis=0)
print("vstack 모양:", stacked.shape, "/ column_stack 모양:", sensors.shape)
print("섞어 낸 평균 앞 3개:", mixed_average[:3])
# 화면: vstack 모양: (4, 20) / column_stack 모양: (20, 4)
# 화면: 섞어 낸 평균 앞 3개: [382.25 382.   387.5 ]
# 첫 값은 (20 + 214 + 1037 + 258) ÷ 4 = 382.25, 초와 압력과 힘을 섞어서 뜻이 없어요. 쌓은 뒤에는 shape 로 방향을 확인해요.

same_table = np.array_equal(stacked.T, sensors)   # .T(전치)는 줄과 칸을 서로 바꿔요
print("vstack 한 것에 .T 를 붙이면 sensors 와 같나:", same_table)
# 화면: vstack 한 것에 .T 를 붙이면 sensors 와 같나: True

# ------------------------------------------------------------
# 1-8. 길이가 안 맞으면 어떻게 될까
# ------------------------------------------------------------
print("\n--- " + '1-8. 길이가 안 맞으면 어떻게 될까' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 합치기는 개수가 같을 때만 돼요. column_stack 과 vstack 은 에러로 멈추지만 hstack 은 안 멈추고 그냥 이어요.
# 예시: 줄넘기 공책만 하루가 빠지면 날짜가 밀려 엉뚱한 날끼리 짝이 돼요. 그래서 짝이 안 맞으면 멈추는 게 안전해요.
running = np.array([10, 20, 30])    # 3개
jumping = np.array([1, 2])          # 2개
print(np.hstack([running, jumping]))     # hstack 은 에러 없이 5개가 돼요
# 화면: [10 20 30  1  2]
# 조심: np.column_stack([running, jumping]) 은 에러가 나요 (앞의 # 을 지우면 확인할 수 있어요).
#   ValueError: all the input array dimensions except for the concatenation axis must match exactly,
#   but along dimension 0, the array at index 0 has size 3 and the array at index 1 has size 2

short = cylinder_pressure[:19]          # 실린더압력에서 마지막 하나를 뺀 19개
print("사이클타임 개수:", cycle_time.size, "/ short 개수:", short.size)
print("hstack 모양:", np.hstack([cycle_time, short]).shape)
# 화면: 사이클타임 개수: 20 / short 개수: 19
# 화면: hstack 모양: (39,)
# 20 + 19 = 39 개가 한 줄로 이어졌어요. 길이가 틀렸다고 알려 주지 않아요.
# 조심: column_stack / vstack 은 아래처럼 에러가 나요. 메시지는 뒤쪽 반만 읽으면 돼요.
#   np.column_stack([cycle_time, short])  -> ValueError: ... along dimension 0, ... index 0 has size 20 and ... index 1 has size 19
#   np.vstack([cycle_time, short])        -> ValueError: ... along dimension 1, ... index 0 has size 20 and ... index 1 has size 19
#   "0번째로 준 상자는 20개인데 1번째 상자는 19개다" 라는 말이니, 그걸 보고 길이를 맞추면 돼요.

# ▶ 1단계 기억: CSV 는 loadtxt(skiprows=1, utf-8-sig)로 읽고 column_stack 으로 표를 만들어요. 쌓은 뒤에는 shape 를 꼭 확인해요(vstack 은 방향이 틀려도, hstack 은 길이가 틀려도 에러가 안 나요). axis=0 은 열마다, axis=1 은 행마다예요.


# ############################################################
# 2단계. 빈 칸(nan) 다루기
# ############################################################
print("\n\n" + "=" * 60 + "\n  " + '2단계. 빈 칸(nan) 다루기' + "\n" + "=" * 60)  # (터미널 구분선)

# ------------------------------------------------------------
# 2-1. 빈 칸이 있는 파일을 loadtxt 로 읽으면 멈춰요
# ------------------------------------------------------------
print("\n--- " + '2-1. 빈 칸이 있는 파일을 loadtxt 로 읽으면 멈춰요' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 센서가 신호를 못 보내 값이 비는 것을 결측(missing value)이라고 해요. np.loadtxt 는 빈 칸을 숫자로 못 바꿔 에러로 멈춰요.
# 예시: 점수표에 한 명이 빈칸이면 "1, 2, (빈칸), 4" 의 합을 구하라고 해도 막혀요.
cooler_file = open(cooler_path, encoding="utf-8-sig")
all_lines = cooler_file.readlines()          # 모든 줄을 목록으로 (0번째가 열 이름 줄)
cooler_file.close()
print(all_lines[5].strip())                  # 5번째 줄 = 시점 5
# 화면: 5,35.3,,44.8,57.1,0
# 쉼표 두 개(,,) 사이가 빈 칸이에요. 진동 칸이 비었어요.
# 조심: 이 파일을 1-3처럼 loadtxt 로 읽으면 에러가 나요 (앞의 # 을 지우면 확인할 수 있어요).
#   np.loadtxt(cooler_path, delimiter=",", skiprows=1, encoding="utf-8-sig")
#   -> ValueError: could not convert string '' to float64 at row 4, column 3.
#   '' 는 빈 칸이에요. row 는 열 이름을 뺀 데이터 줄을 0부터 센 번호(row 4 = 시점 5), column 은 1부터 센 번호(column 3 = 진동)예요.

# ------------------------------------------------------------
# 2-2. genfromtxt 는 빈 칸에 nan 을 넣고 읽어요
# ------------------------------------------------------------
print("\n--- " + '2-2. genfromtxt 는 빈 칸에 nan 을 넣고 읽어요' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: np.genfromtxt 는 빈 칸을 만나도 멈추지 않고 nan(Not a Number, "값이 없다"는 표시, 0 이 아니에요)을 넣어요.
# 예시: 점수표의 빈칸에 "모름"이라고 적고 계속 읽는 거예요. (줄 전체가 빈 줄이면 건너뛰어요)
lines = ["1,70", "2,", "3,90"]                                 # 2번 학생 점수 칸이 비었어요
scores = np.genfromtxt(lines, delimiter=",", usecols=1)         # 빈 칸 자리에 nan
print(scores)
# 화면: [70. nan 90.]

# 예시: 유압쿨러 파일을 읽어요. 첫 줄 건너뛰기 옵션 이름이 skip_header 예요 (loadtxt 는 skiprows).
cooler = np.genfromtxt(cooler_path, delimiter=",", skip_header=1, encoding="utf-8-sig")
print("모양:", cooler.shape)
print("앞 2줄:")
print(cooler[:2])
# 화면: 모양: (20, 6)
# 화면: 앞 2줄:
# 화면: [[ 1.   35.3   0.52 45.1  57.2   0.  ]
# 화면:  [ 2.   35.4   0.52 44.9  57.5   0.  ]]

cycle = cooler[:, 0].astype(int)    # [:, 0] 은 모든 줄의 0번 칸, astype(int) 는 5.0 을 5 로 바꿔요
oil_temperature = cooler[:, 1]
vibration = cooler[:, 2]
print("진동:", vibration)
# 화면: 진동: [0.52 0.52 0.56 0.52  nan 0.51 0.51 0.52 0.54  nan 0.53 0.52 0.5  0.55
# 화면:   nan 0.52 0.56 0.95 0.97 0.99]

cooling_efficiency = cooler[:, 3]
cooling_power = cooler[:, 4]
status = cooler[:, 5]
print("status(고장이면 1):", status)
# 화면: status(고장이면 1): [0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 1. 1. 1.]
# 진동 5번째, 10번째, 15번째가 nan 이에요.
# 조심: genfromtxt 에 skiprows 를 쓰면 에러가 나요. genfromtxt 는 skip_header 를 써요.
#   np.genfromtxt(cooler_path, delimiter=",", skiprows=1, encoding="utf-8-sig")
#   -> TypeError: genfromtxt() got an unexpected keyword argument 'skiprows'

# ------------------------------------------------------------
# 2-3. nan 이 하나만 섞여도 평균이 nan 이에요  (함정 1)
# ------------------------------------------------------------
print("\n--- " + '2-3. nan 이 하나만 섞여도 평균이 nan 이에요 (함정 1)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 모르는 숫자가 하나라도 있으면 합계도 평균도 최댓값도 표준편차도 몰라요. 그런데 에러가 안 나고 결과만 nan 이에요.
# 예시: 친구 3명 점수가 70, 80, ??? 면 70 + 80 + 모름 = 모름이라 평균도 모름(nan)이에요.
scores = np.array([70, 80, np.nan])
average_score = np.mean(scores)        # mean 은 평균
print("평균 점수:", average_score)
# 화면: 평균 점수: nan

print("최댓값:", np.max(scores))
print("합계:", np.sum(scores))
print("표준편차:", np.std(scores))
# 화면: 최댓값: nan
# 화면: 합계: nan
# 화면: 표준편차: nan

average_vibration = np.mean(vibration)       # 진동 20개 중 빈 칸은 3개뿐인데도?
print("진동 평균:", average_vibration)
print("진동 최댓값:", np.max(vibration))
# 화면: 진동 평균: nan
# 화면: 진동 최댓값: nan
# 3개만 비었는데 전부 nan 이에요. 결과에 nan 이 보이면 "어딘가 비어 있다"는 신호로 읽어요.

# ------------------------------------------------------------
# 2-4. == 로는 nan 을 못 찾아요  (함정 2)
# ------------------------------------------------------------
print("\n--- " + '2-4. == 로는 nan 을 못 찾아요 (함정 2)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: nan 은 자기 자신과도 "같지 않다"고 정해져 있어서 == 로 찾으면 하나도 못 찾아요. 에러도 없어요.
# 예시: 나이를 비밀로 한 두 사람이 동갑인지는 알 수 없으니 "같다"가 아니에요(False).
scores = np.array([70, 80, np.nan])
print(scores == np.nan)         # 칸마다 "nan 과 같나?"
print(np.nan == np.nan)         # nan 끼리도 같나?
# 화면: [False False False]
# 화면: False

found = vibration == np.nan                # True 의 개수가 .sum() 이에요
print("== 로 찾은 nan 개수:", found.sum())
# 화면: == 로 찾은 nan 개수: 0
# 3개가 있는데 0개를 찾았어요. 그래서 nan 은 다음 항목의 np.isnan 으로 찾아요.

# ------------------------------------------------------------
# 2-5. nan 은 np.isnan 으로 찾아요
# ------------------------------------------------------------
print("\n--- " + '2-5. nan 은 np.isnan 으로 찾아요' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: np.isnan 은 칸마다 "nan 이야?" 를 물어 True/False 상자를 줘요. 상자[조건] 을 쓰면 True 인 칸만 남아요.
# 예시: 숫자 10, 20, 30 중에서 15보다 큰 것만 고르면 20, 30 이에요.
numbers = np.array([10, 20, 30])
print(numbers[numbers > 15])      # 15보다 큰가? 가 True 인 칸만 남겨요
# 화면: [20 30]

scores = np.array([70, 80, np.nan])
is_blank = np.isnan(scores)
print("빈칸인가?:", is_blank)
print("빈칸 개수:", is_blank.sum())
# 화면: 빈칸인가?: [False False  True]
# 화면: 빈칸 개수: 1

is_blank_vibration = np.isnan(vibration)
print("진동 빈칸 개수:", is_blank_vibration.sum())
print("빈 칸이 난 시점:", cycle[is_blank_vibration])     # 빈 칸 자리의 시점만 꺼내요
# 화면: 진동 빈칸 개수: 3
# 화면: 빈 칸이 난 시점: [ 5 10 15]
# 5칸마다 하나씩 비었어요. 이렇게 규칙적이면 우연보다 기록 방식을 먼저 의심해요. 빈 칸 위치가 원인의 단서예요.

blank_per_column = np.isnan(cooler).sum(axis=0)      # 표 전체에서 열마다 nan 개수 (axis=0 은 1-5)
print("열별 nan 개수:", blank_per_column)
print("전체 nan 개수:", np.isnan(cooler).sum())
# 화면: 열별 nan 개수: [0 0 3 0 0 0]
# 화면: 전체 nan 개수: 3
# 열 순서는 cycle, oil_temperature, vibration, cooling_efficiency, cooling_power, status 라서 빈 칸은 전부 진동(2번 칸)에 있어요.

# ------------------------------------------------------------
# 2-6. 조건으로 셀 때도 nan 은 조용히 빠져요  (함정 2)
# ------------------------------------------------------------
print("\n--- " + '2-6. 조건으로 셀 때도 nan 은 조용히 빠져요 (함정 2)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: nan 은 "작다"도 "크다"도 아니라 어느 비교에도 False 예요. 조건으로 세면 어디에도 안 세어져요.
#       그래서 센 숫자를 더해 전체와 맞춰 보는 습관이 필요해요.
# 예시: [70, 80, 모름, 90] 에서 80 미만 1명 + 80 이상 2명 = 3명인데 전체는 4명이에요. 한 명이 사라졌어요.
scores = np.array([70, 80, np.nan, 90])
low = scores < 80
high = scores >= 80
print(low.sum() + high.sum(), "/ 전체", scores.size)
# 화면: 3 / 전체 4

below = vibration < 0.7
above = vibration >= 0.7
print("0.7 미만:", below.sum(), "/ 0.7 이상:", above.sum())
print("더하면:", below.sum() + above.sum(), "/ 전체", vibration.size)
# 화면: 0.7 미만: 14 / 0.7 이상: 3
# 화면: 더하면: 17 / 전체 20
# 14 + 3 = 17 이라 전체 20 에서 3개가 빠졌어요. 17 과 20 이 다르면 어딘가 빠진 거예요.

# ------------------------------------------------------------
# 2-7. nan 을 빼고 계산하기 (nanmean 형제들)
# ------------------------------------------------------------
print("\n--- " + '2-7. nan 을 빼고 계산하기 (nanmean 형제들)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 이름 앞에 nan 이 붙은 함수는 빈칸을 건너뛰고 아는 숫자로만 계산해요.
#       nanmean(평균) nanstd(표준편차) nansum(합계) nanmin(최솟값) nanmax(최댓값)
# 예시: 점수 70, 80, ??? 면 아는 두 명만 봐서 (70 + 80) ÷ 2 = 75 예요. 3으로 나누면 안 돼요.
scores = np.array([70, 80, np.nan])
average_score = np.nanmean(scores)        # nan 은 빼고 평균
print("빈칸 빼고 평균:", average_score)
# 화면: 빈칸 빼고 평균: 75.0

# 예시: 기계 온도 9번 중 4번째는 센서 고장으로 빈칸이에요. 손계산: 19+20+18+25+19+20+19+20 = 160, 160 ÷ 8 = 20
temperatures_with_blank = np.array([19, 20, 18, np.nan, 25, 19, 20, 19, 20])
average_temperature = np.nanmean(temperatures_with_blank)
print("빈칸 빼고 평균 온도:", average_temperature)
# 화면: 빈칸 빼고 평균 온도: 20.0

vibration_std = np.nanstd(vibration)
vibration_sum = np.nansum(vibration)
print("진동 표준편차:", round(vibration_std, 4))     # round(값, 4) 는 소수 4자리까지
print("진동 합계:", round(vibration_sum, 3))
print("진동 최솟값, 최댓값:", np.nanmin(vibration), np.nanmax(vibration))
# 화면: 진동 표준편차: 0.1697
# 화면: 진동 합계: 10.29
# 화면: 진동 최솟값, 최댓값: 0.5 0.99

# ------------------------------------------------------------
# 2-8. nanmean 은 몇 개로 나눈 평균일까?
# ------------------------------------------------------------
print("\n--- " + '2-8. nanmean 은 몇 개로 나눈 평균일까?' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: nanmean 은 "성한 값의 개수"로 나눈 평균이에요. 전체 개수로 나누면 값이 달라요.
#       어느 쪽이 맞는지는 빈 칸의 이유가 정해요. ~ (물결표)는 True 와 False 를 뒤집는 기호예요.
# 예시: 비 온 날이 빈칸인 한 달 줄넘기 기록은, 적힌 날수로 나누면 "넘은 날의 평균", 한 달 날수로 나누면 "비 온 날을 0개로 친 평균"이에요.
total = np.nansum(temperatures_with_blank)          # 2-7의 온도 9개, 합계 160
is_nan = np.isnan(temperatures_with_blank)
is_known = ~is_nan                                  # 뒤집어서 "아는 값이면 True"
known_count = is_known.sum()                        # 아는 값의 개수
print("합계:", total, "/ 아는 값 개수:", known_count)
# 화면: 합계: 160.0 / 아는 값 개수: 8

average_known = total / known_count
average_all = total / temperatures_with_blank.size
print("아는 값 개수로 나눈 평균:", average_known)
print("전체 개수로 나눈 평균:", round(average_all, 2))
# 화면: 아는 값 개수로 나눈 평균: 20.0
# 화면: 전체 개수로 나눈 평균: 17.78
# 160 ÷ 8 = 20 은 nanmean 과 같고, 160 ÷ 9 = 17.78 은 빈칸을 0 으로 친 평균이에요.

vibration_known = (~np.isnan(vibration)).sum()
average_17 = vibration_sum / vibration_known
average_20 = vibration_sum / vibration.size
print("아는 값 개수:", vibration_known, "/ 전체:", vibration.size)
print("17개로 나눈 평균:", round(average_17, 4))
print("20개로 나눈 평균:", round(average_20, 4))
# 화면: 아는 값 개수: 17 / 전체: 20
# 화면: 17개로 나눈 평균: 0.6053
# 화면: 20개로 나눈 평균: 0.5145
# 파일에는 빈 칸의 이유가 안 적혀 있어요. 함수를 고르기 전에 빈 칸의 뜻부터 정하세요.
#   센서가 신호를 못 보냈다면 "모름"이니 17개 평균, 진동이 없어서 기록이 안 됐다면 0 이 맞는 값이니 20개 평균이에요.
# 조심: 상자를 뒤집을 때는 not 이 아니라 ~ 를 써요. not 을 쓰면 에러가 나요.
#   not np.isnan(vibration)
#   -> ValueError: The truth value of an array with more than one element is ambiguous. Use a.any() or a.all()

# ------------------------------------------------------------
# 2-9. 표 전체를 열마다 한 번에 (nanmean, axis=0)
# ------------------------------------------------------------
print("\n--- " + '2-9. 표 전체를 열마다 한 번에 (nanmean, axis=0)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 표 전체에서 열마다 nan 을 빼고 평균을 내요. axis=0 은 1-5 그대로예요.
# 예시: 두 학생 중 한 명의 수학이 빈칸이면 수학 평균은 아는 점수 하나(70)만으로 내요.
grades = np.array([[90, 70], [80, np.nan]])     # 두 번째 학생의 수학이 빈칸
print(grades.mean(axis=0))                      # 그냥 열 평균: 수학 칸이 nan
print(np.nanmean(grades, axis=0))               # nan 빼고 열 평균
# 화면: [85. nan]
# 화면: [85. 70.]

print("그냥 열 평균:", cooler.mean(axis=0))
print("nan 빼고 열 평균:", np.nanmean(cooler, axis=0))
# 화면: 그냥 열 평균: [10.5  38.96   nan 41.11 57.29  0.15]
# 화면: nan 빼고 열 평균: [10.5  38.96  0.61 41.11 57.29  0.15]
# 빈 칸이 있는 열(진동, 2번 칸)만 nan 이 되고, nan 을 빼면 진동이 0.61 로 나와요.

# ▶ 2단계 기억: loadtxt 는 빈 칸에서 멈추고 genfromtxt(skip_header=1)는 nan 을 넣어요. nan 은 == 로 못 찾으니 np.isnan 으로 찾고, 계산에 섞이면 결과가 전부 nan 이고 조건 세기에서는 조용히 빠져요. nanmean 은 성한 값 개수로 나눈 평균이에요.

# ------------------------------------------------------------
# [실습 ①] 진동과 냉각효율을 묶고 결측 세기  (1~2단계 복습)
# ------------------------------------------------------------
print("\n--- " + '[실습 ①] 진동과 냉각효율을 묶고 결측 세기 (1~2단계 복습)' + " " + "-" * 20)  # (터미널 구분선)
# 할 일: ① 진동과 냉각효율을 column_stack 으로 묶고 모양과 차원을 보세요.
#       ② 열마다 빈 칸 수를 세고, 2-5에서 센 전체 nan 개수와 맞는지 보세요.
#       ③ 진동에 빈 칸이 난 시점을 꺼내 보세요.
#       ④ 그냥 열 평균, nan 뺀 열 평균, 표준편차를 나란히 보세요.
#       ⑤ 진동의 빈 칸을 평균(nanmean)으로 채우고, 채우기 전과 평균·표준편차를 비교하세요.
# 힌트: ① 1-4의 column_stack, shape (차원은 .ndim)  ② 2-5의 isnan, sum(axis=0)  ③ 2-5의 cycle[조건]
#       ④ 2-9의 nanmean, 2-7의 nanstd  ⑤ np.where(조건, 참일 때 값, 거짓일 때 값) 예) np.where([True, False], 9, [1, 2]) -> [9 2]
pair = np.column_stack([vibration, cooling_efficiency])      # 20줄 2칸 표
print("① 모양:", pair.shape, "/ 차원:", pair.ndim)
# 화면: ① 모양: (20, 2) / 차원: 2

blank_counts = np.isnan(pair).sum(axis=0)                    # 칸마다 nan 개수
print("② 열별 nan 개수:", blank_counts)
print("   열별 합:", blank_counts.sum(), "/ 2-5에서 센 전체 nan:", np.isnan(cooler).sum())
# 화면: ② 열별 nan 개수: [3 0]
# 화면:    열별 합: 3 / 2-5에서 센 전체 nan: 3

first_blank = np.isnan(pair[:, 0])                           # 0번 칸(진동)에서 nan 인 줄이 True
print("③ 진동 빈 칸이 난 시점:", cycle[first_blank])
# 화면: ③ 진동 빈 칸이 난 시점: [ 5 10 15]

pair_mean = pair.mean(axis=0)
pair_nanmean = np.nanmean(pair, axis=0)
pair_nanstd = np.nanstd(pair, axis=0)
print("④ 그냥 열 평균:", pair_mean)
print("   nan 빼고 열 평균:", pair_nanmean)
print("   nan 빼고 표준편차:", pair_nanstd)
# 화면: ④ 그냥 열 평균: [  nan 41.11]
# 화면:    nan 빼고 열 평균: [ 0.61 41.11]
# 화면:    nan 빼고 표준편차: [0.17 9.28]

mean_vibration = np.nanmean(vibration)
filled = np.where(np.isnan(vibration), mean_vibration, vibration)   # nan 인 칸은 평균으로, 아니면 원래 값
print("⑤ 채운 뒤 평균:", round(filled.mean(), 4), "/ 표준편차:", round(filled.std(), 4))
print("   채우기 전 평균:", round(np.nanmean(vibration), 4), "/ 표준편차:", round(np.nanstd(vibration), 4))
print("   남은 nan 개수:", np.isnan(filled).sum())
# 화면: ⑤ 채운 뒤 평균: 0.6053 / 표준편차: 0.1565
# 화면:    채우기 전 평균: 0.6053 / 표준편차: 0.1697
# 화면:    남은 nan 개수: 0
# 검산: 열별 빈 칸 합(3 + 0 = 3)이 전체 nan 개수 3 과 같아요.
# 평균은 그대로인데 표준편차는 줄었어요. 평균과 같은 값 3개는 평균에서 0 만큼 떨어져 있어 흩어짐을 줄여요. 공짜가 아니에요.
# 주의: 4단계 이상 탐지는 표준편차로 기준을 잡아요. 표준편차가 작아지면 평소 값도 "이상"으로 걸리기 쉬우니
#       빈 칸을 채웠다면 그 사실을 적어 두세요. (지울지 채울지는 교재 15단원 결측치에서 다뤄요)


# ############################################################
# 3단계. 센서 자 맞추기
# ############################################################
print("\n\n" + "=" * 60 + "\n  " + '3단계. 센서 자 맞추기' + "\n" + "=" * 60)  # (터미널 구분선)

# ------------------------------------------------------------
# 3-1. 센서마다 자(크기)가 달라요  (함정 3)
# ------------------------------------------------------------
print("\n--- " + '3-1. 센서마다 자(크기)가 달라요 (함정 3)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 진동은 0.5 근처, 냉각효율은 40 대처럼 센서마다 값의 크기(자)가 달라요. "평균에서 2 이상 떨어지면 이상"을
#       똑같이 쓰면 어떤 센서는 거의 다 걸리고 어떤 센서는 하나도 안 걸려요. 규칙이 아니라 자가 안 맞는 거예요.
# 예시: 몸무게(60kg 근처)와 체온(36도 근처)에 "평균에서 2 벗어나면 적자"를 쓰면 몸무게만 자주 적혀요. (체온 2도는 큰 차이인데도요)
body_weights = np.array([58, 60, 62])
body_temperatures = np.array([36.4, 36.5, 36.6])
far_weight = np.abs(body_weights - 60).max()              # abs 는 절댓값(부호 떼기), 평균과 가장 먼 차이
far_temperature = np.abs(body_temperatures - 36.5).max()
print("몸무게에서 가장 먼 차이:", far_weight)
print("체온에서 가장 먼 차이:", round(far_temperature, 1))
# 화면: 몸무게에서 가장 먼 차이: 2
# 화면: 체온에서 가장 먼 차이: 0.1

print("오일온도:", np.nanmin(oil_temperature), "~", np.nanmax(oil_temperature))     # nanmin/nanmax 는 빈칸 빼고 재요
print("진동:", np.nanmin(vibration), "~", np.nanmax(vibration))
print("냉각효율:", np.nanmin(cooling_efficiency), "~", np.nanmax(cooling_efficiency))
# 화면: 오일온도: 35.3 ~ 57.9
# 화면: 진동: 0.5 ~ 0.99
# 화면: 냉각효율: 19.0 ~ 45.3

average_vibration = np.nanmean(vibration)                 # 진동: 평균, 차이의 절댓값, 2 보다 큰 칸 세기
gap_vibration = np.abs(vibration - average_vibration)
count_vibration = (gap_vibration > 2).sum()
print("진동에서 2 이상 떨어진 값:", count_vibration, "개")
# 화면: 진동에서 2 이상 떨어진 값: 0 개

average_efficiency = np.nanmean(cooling_efficiency)       # 냉각효율도 똑같이
gap_efficiency = np.abs(cooling_efficiency - average_efficiency)
count_efficiency = (gap_efficiency > 2).sum()
print("냉각효율에서 2 이상 떨어진 값:", count_efficiency, "개")
# 화면: 냉각효율에서 2 이상 떨어진 값: 20 개

average_oil = np.mean(oil_temperature)                    # 오일온도도 똑같이
gap_oil = np.abs(oil_temperature - average_oil)
count_oil = (gap_oil > 2).sum()
print("오일온도에서 2 이상 떨어진 값:", count_oil, "개")
# 화면: 오일온도에서 2 이상 떨어진 값: 19 개
# 냉각효율은 20개 전부, 오일온도는 19개, 진동은 0개예요. 진동의 가장 큰 값 0.99 도 평균 0.61 에서 0.4 만 떨어져 있어서 2 를 넘을 수가 없어요.
# 같은 "2" 가 진동에는 너무 크고 냉각효율에는 아주 작아요.

# ------------------------------------------------------------
# 3-2. 정답 칸(status)으로 진짜 고장 시점 보기
# ------------------------------------------------------------
print("\n--- " + '3-2. 정답 칸(status)으로 진짜 고장 시점 보기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 이 파일에는 실제로 고장 났는지 적은 정답 칸 status(고장이면 1)가 있어요. 3-1에서 0개가 걸린 진동이 정말 이상 없었는지 확인해 봐요.
# 예시: 시험 답안지에 정답이 같이 붙어 있으면 내 풀이가 맞았는지 채점할 수 있어요.
is_fail = status == 1                               # status 가 1 인 칸이 True
print("고장 시점:", cycle[is_fail])
print("그때 진동:", vibration[is_fail])
print("평소 진동 앞 5개:", vibration[:5])
# 화면: 고장 시점: [18 19 20]
# 화면: 그때 진동: [0.95 0.97 0.99]
# 화면: 평소 진동 앞 5개: [0.52 0.52 0.56 0.52  nan]

fail_average = vibration[is_fail].mean()
normal_average = np.nanmean(vibration[:17])         # 평소 값은 고장 전 앞 17개의 평균
ratio = round(fail_average / normal_average, 2)
print("평소의 몇 배인가:", ratio)
# 화면: 평소의 몇 배인가: 1.84
# 고장 때 진동은 평소의 약 1.84배라 분명히 이상한데 3-1에서는 0개가 걸렸어요.
# 주의: 정답을 보고 규칙을 만들면 채점이 아니에요. 규칙은 status 를 안 보고 만들고, 5-8에서 마지막에 맞춰 봐요.

# ------------------------------------------------------------
# 3-3. 정규화 = 0 과 1 사이로 맞추기
# ------------------------------------------------------------
print("\n--- " + '3-3. 정규화 = 0 과 1 사이로 맞추기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 가장 작은 값은 0, 가장 큰 값은 1 이 되게 모든 값을 줄이거나 늘려요.  식: (값 - 최솟값) ÷ (최댓값 - 최솟값)
# 예시: 10, 20, 30, 50 은 최솟값 10, 전체 길이 40 이라 10 -> 0, 20 -> 0.25, 30 -> 0.5, 50 -> 1 이에요.
small_numbers = np.array([10, 20, 30, 50])
low_value = small_numbers.min()
high_value = small_numbers.max()
scaled_numbers = (small_numbers - low_value) / (high_value - low_value)   # 상자 전체를 한꺼번에 계산
print(scaled_numbers)
# 화면: [0.   0.25 0.5  1.  ]

# 예시: 오일온도를 정규화해요. 평소 값은 35.3 ~ 35.5 이고 고장 때는 57.8 이상이에요.
oil_low = oil_temperature.min()
oil_high = oil_temperature.max()
scaled_oil = (oil_temperature - oil_low) / (oil_high - oil_low)
print("정규화 앞 5개:", scaled_oil[:5])
print("정규화 뒤 3개:", scaled_oil[-3:])      # [-3:] 은 뒤에서 3개
print("최솟값, 최댓값:", scaled_oil.min(), scaled_oil.max())
# 화면: 정규화 앞 5개: [0. 0. 0. 0. 0.]
# 화면: 정규화 뒤 3개: [1. 1. 1.]
# 화면: 최솟값, 최댓값: 0.0 1.0
# 조심: 앞 5개가 [0. 0. 0. 0. 0.] 으로 보여도 진짜 0 은 아니에요. 맨 위에서 소수를 2자리까지만 보이게 했기 때문이에요.

print("두 번째 값:", scaled_oil[1])             # 하나를 꺼내 그대로 보면 알 수 있어요
# 화면: 두 번째 값: 0.004424778761062009
# 0.0044 가 "0." 으로 보였어요. 화면에 0 이라고 값이 0 인 건 아니에요. 또 튀는 값이 있으면 자가 길어져서 평소 값이 전부 0 근처에 몰려요.

is_small = scaled_oil[:15] < 0.05
print("앞 15개 중 0.05 보다 작은 개수:", is_small.sum())
# 화면: 앞 15개 중 0.05 보다 작은 개수: 15

# ------------------------------------------------------------
# 3-4. 정규화의 약점과 np.clip
# ------------------------------------------------------------
print("\n--- " + '3-4. 정규화의 약점과 np.clip' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 정규화의 자는 지금까지의 데이터로 만들어서, 새 값이 지금까지의 최댓값보다 크면 1 을 넘어요.
#       np.clip 은 값을 정해 둔 위아래 범위 안으로 잘라 넣어요.
# 예시: 작년 기록으로 0~100점 자를 만들었는데 올해 101점, 150점이 나오면 "넘으면 100 으로 적자"가 clip 이에요.
#       대신 둘 다 100 이 되어 얼마나 넘었는지는 사라져요.
points = np.array([-5, 50, 150])         # 범위를 벗어난 값이 둘
clipped = np.clip(points, 0, 100)        # 0 보다 작으면 0, 100 보다 크면 100
print(clipped)
# 화면: [  0  50 100]

new_value = 62.0                          # 새로 들어온 오일온도 (지금까지 최대는 57.9)
scaled_new = (new_value - oil_low) / (oil_high - oil_low)
clipped_new = np.clip(scaled_new, 0, 1)
print("정규화한 새 값:", round(scaled_new, 4))
print("np.clip 으로 묶으면:", clipped_new)
# 화면: 정규화한 새 값: 1.1814
# 화면: np.clip 으로 묶으면: 1.0
# 기존 자(35.3 ~ 57.9)로 재면 1 을 넘어요. clip 으로 묶을 수 있지만 얼마나 벗어났는지는 사라져요. 묶을지는 상황에 따라 정해요.

# ------------------------------------------------------------
# 3-5. 평균과의 차이 구하기
# ------------------------------------------------------------
print("\n--- " + '3-5. 평균과의 차이 구하기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 각 값이 평균보다 얼마나 위인지 아래인지 봐요.  차이 = 값 - 평균  (이제부터는 빈칸 없는 깨끗한 온도 8개로 연습해요)
# 예시: 반 평균 70점일 때 내 90점은 +20(위), 친구 65점은 -5(아래)예요.
my_score = 90
difference = my_score - 70
print("평균과의 차이:", difference)
# 화면: 평균과의 차이: 20

temperatures = np.array([19, 20, 18, 25, 19, 20, 19, 20])     # 평균은 20도
differences = temperatures - 20                                # 숫자 8개가 한꺼번에 계산돼요
print("평균과의 차이들:", differences)
# 화면: 평균과의 차이들: [-1  0 -2  5 -1  0 -1  0]
# 4번째 온도 25도가 평균보다 +5 로 제일 멀리 있어요.

# ------------------------------------------------------------
# 3-6. 보통 얼마나 흩어져 있나 (표준편차, np.std)
# ------------------------------------------------------------
print("\n--- " + '3-6. 보통 얼마나 흩어져 있나 (표준편차, np.std)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: "값들이 평균에서 보통 이만큼씩 떨어져 있어요"를 알려 주는 숫자가 표준편차예요. 작으면 비슷하고 크면 들쭉날쭉해요.
# 예시: 두 반 평균이 70점이어도 A반 68, 72, 68, 72 는 보통 2점쯤, B반 50, 90, 50, 90 은 보통 20점쯤 떨어져 있어요.
class_a = np.array([68, 72, 68, 72])
spread_a = np.std(class_a)              # std 는 "보통 떨어진 정도"
print("A반 보통 거리:", spread_a)
# 화면: A반 보통 거리: 2.0

class_b = np.array([50, 90, 50, 90])
spread_b = np.std(class_b)
print("B반 보통 거리:", spread_b)
# 화면: B반 보통 거리: 20.0

spread_temperature = np.std(temperatures)      # 온도 8개는 평균 20도에서 보통 몇 도 떨어졌을까
print("온도 보통 거리:", spread_temperature)
# 화면: 온도 보통 거리: 2.0
# 보통 2도쯤인데 25도는 5도나 떨어졌어요.
# 참고: np.std 는 "개수(N)로 나눠서" 계산해요. Pandas(다음 단원)의 std 는 "개수-1" 로 나누는 게 기본이라 같은 데이터인데도 값이 조금 달라요.
#       이 파일의 표준편차는 전부 N 으로 낸 거예요.

# ------------------------------------------------------------
# 3-7. 표준화 = Z점수
# ------------------------------------------------------------
print("\n--- " + '3-7. 표준화 = Z점수' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 자를 맞추는 두 번째 방법이에요.  Z점수 = (값 - 평균) ÷ 표준편차  = "내 값이 보통 거리의 몇 배나 떨어졌나".
#       표준화하면 평균 0, 표준편차 1 이 돼요. 클수록 튀는 값이고, 단위가 없어서 센서가 달라도 비교할 수 있어요.
# 예시: 반 평균 70점, 보통 거리 10점일 때 내 90점은 차이 20 ÷ 10 = Z점수 2 (보통 거리의 2배)예요.
difference = 90 - 70
z_score = difference / 10          # 차이를 보통 거리 10 으로 나눠요
print("Z점수:", z_score)
# 화면: Z점수: 2.0

# 예시: 25도의 손계산은 차이 5, Z점수 5 ÷ 2 = 2.5 예요. 온도 8개를 한꺼번에 계산해요.
average_temperature = np.mean(temperatures)
spread_temperature = np.std(temperatures)
z_scores = (temperatures - average_temperature) / spread_temperature
print("Z점수들:", z_scores)
# 화면: Z점수들: [-0.5  0.  -1.   2.5 -0.5  0.  -0.5  0. ]
# 25도만 2.5 로 혼자 커요. 나머지는 1 안쪽이에요.

print("Z점수의 평균:", z_scores.mean())          # 표준화한 값의 평균은 0, 표준편차는 1
print("Z점수의 표준편차:", z_scores.std())
# 화면: Z점수의 평균: 0.0
# 화면: Z점수의 표준편차: 1.0

average_oil = np.mean(oil_temperature)           # 오일온도도 똑같이 표준화
spread_oil = np.std(oil_temperature)
z_oil = (oil_temperature - average_oil) / spread_oil
print("오일온도 Z점수 앞 3개:", z_oil[:3])
print("오일온도 Z점수 뒤 3개:", z_oil[-3:])
# 화면: 오일온도 Z점수 앞 3개: [-0.46 -0.45 -0.45]
# 화면: 오일온도 Z점수 뒤 3개: [2.37 2.37 2.38]
# 평소 값은 -0.5 근처, 고장 때(마지막 3개)는 2.37 이상이에요.

# ------------------------------------------------------------
# 3-8. 센서 셋을 같은 자 위에 올리기
# ------------------------------------------------------------
print("\n--- " + '3-8. 센서 셋을 같은 자 위에 올리기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 3-1에서 0개가 걸린 진동도, 단위가 다른 냉각효율도 표준화하면 같은 자 위에 올라가요.
#       빈 칸이 있는 진동만 nanmean 과 nanstd 를 써요. 그냥 mean 을 쓰면 20개가 전부 nan 이에요(2-3).
# 예시: 국어(100점 만점)와 체육(10점 만점)은 그대로 비교 못 해도 "반 평균에서 보통 거리의 몇 배"로 바꾸면 같은 자로 비교돼요.
spread_vibration = np.nanstd(vibration)                                     # 진동 표준편차 (빈칸 빼고)
z_vibration = (vibration - average_vibration) / spread_vibration            # 3-1의 진동 평균으로 표준화
print("진동 Z점수 뒤 3개:", z_vibration[-3:])
# 화면: 진동 Z점수 뒤 3개: [2.03 2.15 2.27]

spread_efficiency = np.std(cooling_efficiency)
z_efficiency = (cooling_efficiency - average_efficiency) / spread_efficiency
print("냉각효율 Z점수 뒤 3개:", z_efficiency[-3:])
# 화면: 냉각효율 Z점수 뒤 3개: [-2.37 -2.38 -2.38]

print("오일온도:", z_oil[-3:])                  # 고장 난 마지막 3개 시점을 나란히
print("진동    :", z_vibration[-3:])
print("냉각효율:", z_efficiency[-3:])
# 화면: 오일온도: [2.37 2.37 2.38]
# 화면: 진동    : [2.03 2.15 2.27]
# 화면: 냉각효율: [-2.37 -2.38 -2.38]
# 3-1에서 0개였던 진동이 여기서는 2 를 넘어요. 부호를 보세요. 온도와 진동은 올라가고(+) 냉각효율은 내려갔어요(-).

# ▶ 3단계 기억: 센서마다 자가 달라 같은 기준을 쓰면 어떤 센서는 하나도 안 걸려요. 정규화는 0~1 로, 표준화(Z점수 = (값 - 평균) ÷ 표준편차)는 "보통 거리의 몇 배"로 맞춰서 단위가 다른 센서도 한 자로 비교해요. 정답 칸은 마지막에 채점용으로만 써요.


# ############################################################
# 4단계. Z점수로 이상 찾기
# ############################################################
print("\n\n" + "=" * 60 + "\n  " + '4단계. Z점수로 이상 찾기' + "\n" + "=" * 60)  # (터미널 구분선)

# ------------------------------------------------------------
# 4-1. Z점수로 이상 고르기 (3시그마)
# ------------------------------------------------------------
print("\n--- " + '4-1. Z점수로 이상 고르기 (3시그마)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: Z점수에 기준선(임계값)을 그어 이상한 시점을 골라요. 표준편차를 시그마(σ)라고 불러서 "3시그마"는 "Z점수 3"이에요.
#       3시그마 규칙 = "Z점수의 절댓값이 3 을 넘으면 이상"이라는 널리 쓰는 약속이에요. (좌우 대칭 산 모양이면 3 을 넘는 값은 천 개 중 세 개쯤)
#       절댓값을 쓰는 이유는 위로 튄 값과 아래로 떨어진 값을 같이 보려는 거예요.
#       ※ 이 파일은 20줄뿐이라 값이 몇 개 튀어도 Z점수가 3 까지 못 올라가요. 그래서 3 과 함께 2 도 써요. (원본 파일은 50줄이라 3 으로 4개가 잡혀요)
# 예시: 숫자 10, 20, 30 중 15보다 큰 것만 고르던 것(2-5)처럼, Z점수에서는 "절댓값이 2보다 큰 것"을 골라요.
abs_z = np.abs(z_scores)           # 3-7의 온도 Z점수에서 부호를 떼요
is_outlier = abs_z > 2             # 2보다 큰 칸이 True
print("이상한가?:", is_outlier)
print("이상치 후보:", temperatures[is_outlier])
# 화면: 이상한가?: [False False False  True False False False False]
# 화면: 이상치 후보: [25]
# 25도가 걸렸어요. 컴퓨터가 "점검이 필요한 온도"를 알려 준 거예요.

abs_z_oil = np.abs(z_oil)
outside_3 = abs_z_oil > 3
outside_2 = abs_z_oil > 2
print("3 시그마 밖 개수:", outside_3.sum())
print("2 시그마 밖 개수:", outside_2.sum(), "/ 시점", cycle[outside_2])
# 화면: 3 시그마 밖 개수: 0
# 화면: 2 시그마 밖 개수: 3 / 시점 [18 19 20]
# 이상 탐지가 두 줄로 끝났어요. 2 시그마로는 마지막 3개(시점 18, 19, 20)가 걸렸고 3-2의 status 가 1 인 시점과 같아요. (status 를 안 보고 만든 규칙이에요)
# 3 시그마로는 0개예요. 줄이 20개뿐이라 Z점수가 3 까지 못 올라가요. 틀린 게 아니에요.

# ------------------------------------------------------------
# 4-2. 몇 번째 칸이 제일 큰가 (argmax)
# ------------------------------------------------------------
print("\n--- " + '4-2. 몇 번째 칸이 제일 큰가 (argmax)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: max 는 가장 큰 "값", argmax 는 가장 큰 값이 "몇 번째 칸"인지예요. argmin 은 가장 작은 값의 자리예요.
# 예시: "1등 기록이 몇 초야?" 가 max, "1등이 누구야?" 가 argmax 예요.
names = ["철수", "영희", "민수"]
points = np.array([70, 95, 80])         # 이름과 점수는 순서가 짝이에요
best = points.argmax()                  # 가장 큰 점수(95)의 칸 번호 (0부터라서 1)
print("1등 칸 번호:", best)
print("1등:", names[best])
# 화면: 1등 칸 번호: 1
# 화면: 1등: 영희

tie = np.array([5, 9, 9])
print("같은 값이 둘이면:", tie.argmax())
# 화면: 같은 값이 둘이면: 1
# 주의: 가장 큰 값이 여러 개면 argmax 는 맨 앞 칸 번호 하나만 줘요.

biggest = abs_z_oil.argmax()                       # 오일온도 Z점수가 가장 큰 칸
print("가장 큰 Z점수:", round(abs_z_oil.max(), 3))
print("그 시점:", int(cycle[biggest]))              # cycle[칸 번호] 로 시점을 꺼내요
# 화면: 가장 큰 Z점수: 2.378
# 화면: 그 시점: 20

# ------------------------------------------------------------
# 4-3. nan 자리의 Z점수는 nan 이에요
# ------------------------------------------------------------
print("\n--- " + '4-3. nan 자리의 Z점수는 nan 이에요' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: nan 이 섞인 열의 Z점수는 nan 자리도 nan 이고(2-3), > 2 같은 비교에서 False 가 되어 조용히 빠져요.
#       그 자리는 "이상 아님"이 아니라 "판정을 못 한 것"이에요.
# 예시: 채점 못 한 답안지는 "틀림"이 아니라 "채점 안 됨"이에요.
z_scores = np.array([0.5, np.nan, 2.5])
print(np.abs(z_scores) > 2)            # nan 자리는 False
# 화면: [False False  True]

abs_z_vibration = np.abs(z_vibration)
print("3 시그마 밖 개수:", (abs_z_vibration > 3).sum())
print("2 시그마 밖 개수:", (abs_z_vibration > 2).sum(), "/ 시점", cycle[abs_z_vibration > 2])
print("빈 칸 자리의 Z점수:", abs_z_vibration[is_blank_vibration])
# 화면: 3 시그마 밖 개수: 0
# 화면: 2 시그마 밖 개수: 3 / 시점 [18 19 20]
# 화면: 빈 칸 자리의 Z점수: [nan nan nan]
# 결과를 적을 때 "3개는 결측이라 판정에서 빠졌다"를 같이 적으세요.

# ------------------------------------------------------------
# 4-4. 이상치가 자기를 숨겨요  (함정 4, 이 파일의 핵심)
# ------------------------------------------------------------
print("\n--- " + '4-4. 이상치가 자기를 숨겨요 (함정 4, 이 파일의 핵심)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 튀는 값이 평균과 표준편차를 끌어올려서 기준선이 높아지면, 튀는 값 자신도 다른 튀는 값도 평범해 보여요.
#       이게 "이상치가 자기를 숨긴다"예요. (이상치 = 영어로 outlier, 틀린 값이라는 뜻은 아니에요)
# 예시: 줄넘기 [10, 10, 10, 10, 100] 에서 100 은 누가 봐도 튀는데 평균 28, 표준편차 36 이라 Z점수가 (100 - 28) ÷ 36 = 2 뿐이에요.
records = np.array([10, 10, 10, 10, 100])
average_records = np.mean(records)
spread_records = np.std(records)
print("평균:", average_records, "/ 표준편차:", spread_records)
# 화면: 평균: 28.0 / 표준편차: 36.0

z_records = np.abs(records - average_records) / spread_records
print("Z점수:", z_records)
# 화면: Z점수: [0.5 0.5 0.5 0.5 2. ]
# 100 이 이만큼 튀는데 Z점수는 2.0 밖에 안 돼요. 3시그마로는 못 잡아요.

print("사이클타임:", cycle_time)             # 다이캐스팅 사이클타임 20개를 눈으로 먼저 봐요
# 화면: 사이클타임: [  20.   21.   20.   19.   20.   21.   20.   22.   20.   21.   20.   19.
# 화면:    20.   60.   20.   21.   20.  700.   20. 1500.]
# 대부분 19 ~ 22 인데 시점 14(60), 18(700), 20(1500) 세 개가 눈에 띄게 튀어요. 그럼 3시그마는 몇 개를 잡을까요?

average_time = np.mean(cycle_time)
spread_time = np.std(cycle_time)
median_time = np.median(cycle_time)          # 중앙값 = 크기 순으로 줄 세웠을 때 한가운데 값
print("평균:", average_time, "/ 표준편차:", round(spread_time, 2), "/ 중앙값:", median_time)
# 화면: 평균: 130.2 / 표준편차: 347.24 / 중앙값: 20.0
# 평균 130.2 와 중앙값 20.0 이 6배 넘게 달라요. 크게 다르면 값이 한쪽으로 치우친 거라 Z점수를 그대로 믿으면 안 돼요.

z_time = np.abs(cycle_time - average_time) / spread_time
print("3시그마 밖:", (z_time > 3).sum(), "개 / 시점", tick[z_time > 3])
print("2시그마 밖:", (z_time > 2).sum(), "개 / 시점", tick[z_time > 2])
# 화면: 3시그마 밖: 1 개 / 시점 [20]
# 화면: 2시그마 밖: 1 개 / 시점 [20]
# 눈으로는 3개가 수상한데 기계는 1개(시점 20)만 잡았고, 2시그마로 낮춰도 1개예요.
# 범인은 기준이 아니라 표준편차(약 347)예요. 1500 하나가 표준편차를 347 까지 올려서 그 아래로 700 과 60 이 숨었어요.
# 기억할 문장: "이상한 값은 자기가 평균과 표준편차를 끌어올려 자기를 숨겨요."

# ------------------------------------------------------------
# 4-5. 잡힌 것을 빼고 다시 재기
# ------------------------------------------------------------
print("\n--- " + '4-5. 잡힌 것을 빼고 다시 재기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 잡힌 이상치를 빼고 남은 값으로 평균과 표준편차를 다시 재면, 표준편차가 줄어서 숨어 있던 값이 걸려요.
# 예시: 줄넘기 [10, 10, 10, 10, 100] 에서 100 을 빼면 평균 10, 표준편차 0 이라 기준이 아주 빡빡해져요.
keep_records = np.array([10, 10, 10, 10])      # 100 을 뺀 기록
print("표준편차:", np.std(keep_records))
# 화면: 표준편차: 0.0

keep = z_time <= 3                              # 남기는 칸 = 3 이하인 칸
average_second = np.mean(cycle_time[keep])      # cycle_time[keep] 은 True 인 칸의 값만
spread_second = np.std(cycle_time[keep])
print("남은 개수:", keep.sum(), "/ 평균:", round(average_second, 2), "/ 표준편차:", round(spread_second, 2))
# 화면: 남은 개수: 19 / 평균: 58.11 / 표준편차: 151.56

z_second = np.abs(cycle_time - average_second) / spread_second
print("2차 3시그마 밖:", (z_second > 3).sum(), "개 / 시점", tick[z_second > 3])
# 화면: 2차 3시그마 밖: 2 개 / 시점 [18 20]
# 1개였던 것이 2개(시점 18, 20)로 늘었어요. 표준편차가 347 에서 약 152 로 줄어서 700 이 걸렸어요.
# 그런데 아직 60(시점 14)은 숨어 있어요. 한 번 더 빼고 재면?

# ------------------------------------------------------------
# 4-6. 결과가 안 바뀔 때까지 반복하기
# ------------------------------------------------------------
print("\n--- " + '4-6. 결과가 안 바뀔 때까지 반복하기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: "빼고 다시 재기"를 결과가 안 바뀔 때까지 반복해요. 몇 번 돌지는 미리 정하지 않아요.
#       for turn in range(1, 6): turn 에 1~5 를 차례로 넣으며 반복 (최대 5번이 안전장치)
#       if 조건: 조건이 맞을 때만 실행   /   break: 반복 멈추기   /   ~: True 와 False 뒤집기
# 예시: 과자 상자에서 썩은 과자를 골라 버리고, 다시 보니 또 있어서 또 버리고, 더 안 나오면 멈춰요.
mask = np.ones(cycle_time.size, dtype=bool)          # 20칸이 전부 True = 일단 전부 성한 값으로 봐요
for turn in range(1, 6):                             # 아래 들여쓴 줄들을 turn=1, 2, ... 로 반복
    average_now = np.mean(cycle_time[mask])          # 성한 값만으로 평균
    spread_now = np.std(cycle_time[mask])            # 성한 값만으로 표준편차
    far = np.abs(cycle_time - average_now) / spread_now > 3      # 그 자로 20개 전부를 다시 재서 3 넘는 칸
    print(turn, "차: 성한 값", mask.sum(), "개 / 평균", round(average_now, 2), "/ 표준편차", round(spread_now, 2), "/ 걸린 시점", tick[far])
    if np.array_equal(~far, mask):                   # 이번에 안 걸린 칸이 지난번 성한 칸과 같으면(안 바뀌었으면)
        break                                        # 반복을 멈춰요
    mask = ~far                                      # 바뀌었으면 안 걸린 칸을 새 성한 칸으로 삼고 다음 반복
# 화면: 1 차: 성한 값 20 개 / 평균 130.2 / 표준편차 347.24 / 걸린 시점 [20]
# 화면: 2 차: 성한 값 19 개 / 평균 58.11 / 표준편차 151.56 / 걸린 시점 [18 20]
# 화면: 3 차: 성한 값 18 개 / 평균 22.44 / 표준편차 9.14 / 걸린 시점 [14 18 20]
# 화면: 4 차: 성한 값 17 개 / 평균 20.24 / 표준편차 0.73 / 걸린 시점 [14 18 20]
# 표준편차가 347.24 -> 151.56 -> 9.14 -> 0.73 으로 줄어드는 동안 찾은 개수는 1 -> 2 -> 3 개로 늘어 눈으로 센 3개(14, 18, 20)와 같아졌어요.
# 4차는 3차와 결과가 같아서 멈췄어요.
# 조심: 반복해서 뺄 때 조심할 점 둘
#   1) 너무 많이 빼면 표준편차가 계속 작아져서 멀쩡한 값까지 이상이 돼요.
#   2) 뺀 값을 버리면 안 돼요. 1500 은 설비가 정말 그만큼 걸린 것일 수도, 센서 고장일 수도 있어요. 이상 탐지는 "표시하는 일"이고 지울지는 따로 정할 일이에요.

# ------------------------------------------------------------
# 4-7. 기준(임계값)을 바꿔 보기
# ------------------------------------------------------------
print("\n--- " + '4-7. 기준(임계값)을 바꿔 보기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 기준 숫자를 바꿔 가며 몇 개가 걸리는지 봐요. 조금 바꿨는데 답이 확 달라지면 그 판정은 아직 믿기 어렵고,
#       안 바뀌면 경계가 뚜렷한 데이터예요. for t in [1, 2, 3]: 은 "목록의 값을 하나씩 t 에 넣어 아래 줄을 반복"이에요.
# 예시: 합격선을 60, 70, 80점으로 바꿔 보며 합격자가 몇 명인지 세는 거예요.
exam = np.array([55, 65, 75, 85])
for line in [60, 70, 80]:                                            # 합격선을 차례로 line 에 넣어요
    print("합격선", line, "→", (exam >= line).sum(), "명")
# 화면: 합격선 60 → 3 명
# 화면: 합격선 70 → 2 명
# 화면: 합격선 80 → 1 명

for t in [1.0, 1.5, 2.0, 2.5, 3.0]:                                  # 1차 평균·표준편차로 만든 z_time 에서 기준만 바꿔요
    print("1차 |Z| >", t, "→", (z_time > t).sum(), "개", tick[z_time > t])
# 화면: 1차 |Z| > 1.0 → 2 개 [18 20]
# 화면: 1차 |Z| > 1.5 → 2 개 [18 20]
# 화면: 1차 |Z| > 2.0 → 1 개 [20]
# 화면: 1차 |Z| > 2.5 → 1 개 [20]
# 화면: 1차 |Z| > 3.0 → 1 개 [20]
# 1차 표준편차로는 기준을 1.0 까지 내려도 2개고, 60(시점 14)은 어느 기준에서도 안 걸려요.
# 문제는 기준이 아니라 표준편차 347 이에요. 자가 고장 났는데 눈금만 바꾼 셈이에요.

average_final = np.mean(cycle_time[mask])            # 이번에는 4-6에서 마지막으로 남은 성한 값(mask)으로 다시 잰 자를 써요
spread_final = np.std(cycle_time[mask])
z_final = np.abs(cycle_time - average_final) / spread_final
for t in [1.0, 1.5, 2.0, 2.5, 3.0]:
    print("마지막 |Z| >", t, "→", (z_final > t).sum(), "개", tick[z_final > t])
# 화면: 마지막 |Z| > 1.0 → 10 개 [ 2  4  6  8 10 12 14 16 18 20]
# 화면: 마지막 |Z| > 1.5 → 6 개 [ 4  8 12 14 18 20]
# 화면: 마지막 |Z| > 2.0 → 4 개 [ 8 14 18 20]
# 화면: 마지막 |Z| > 2.5 → 3 개 [14 18 20]
# 화면: 마지막 |Z| > 3.0 → 3 개 [14 18 20]
# 자를 고치니 기준 2.5 나 3.0 에서 같은 3개(14, 18, 20)가 나와요. 2.0 으로 낮추면 평소 값(시점 8)이 끼고, 더 낮추면 더 많이 껴요.
# 평소 값은 19 ~ 22 로 거의 같은데도 표준편차가 0.73 이라 작은 차이도 걸리는 거예요.

# ------------------------------------------------------------
# 4-8. 사분위수(IQR)라는 다른 자로 검산
# ------------------------------------------------------------
print("\n--- " + '4-8. 사분위수(IQR)라는 다른 자로 검산' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 평균과 표준편차를 안 쓰고 값을 줄 세운 "자리"로 재는 방법이라 극단값 하나에 안 끌려가요.
#       아래에서 25% 자리 값이 q1(1사분위수), 75% 자리 값이 q3(3사분위수), IQR = q3 - q1 = 가운데 절반이 퍼진 폭이에요.
#       q1 - 1.5 × IQR 아래이거나 q3 + 1.5 × IQR 위인 값을 이상으로 봐요. (1.5 는 널리 쓰는 약속)
# 예시: 기록 [10, 20, ..., 80, 1000] 은 q1 30, q3 70, IQR 40, 위쪽 경계 70 + 1.5 × 40 = 130 이라 1000 이 걸려요.
records = np.array([10, 20, 30, 40, 50, 60, 70, 80, 1000])
q1, q3 = np.percentile(records, [25, 75])      # percentile 은 "몇 % 자리의 값", 답 두 개를 q1, q3 에 받아요
iqr = q3 - q1
high = q3 + 1.5 * iqr                          # 위쪽 경계
print("q1:", q1, "/ q3:", q3, "/ IQR:", iqr, "/ 위쪽 경계:", high)
# 화면: q1: 30.0 / q3: 70.0 / IQR: 40.0 / 위쪽 경계: 130.0

records = np.array([10, 20, 30, 40, 50, 60, 70, 80, 100000])    # 1000 을 100000 으로 바꿔도
q1, q3 = np.percentile(records, [25, 75])
print("q1:", q1, "/ q3:", q3)
# 화면: q1: 30.0 / q3: 70.0
# q1 과 q3 는 그대로예요.

q1, q3 = np.percentile(cycle_time, [25, 75])          # 사이클타임에 같은 일을 해요
iqr = q3 - q1
low = q1 - 1.5 * iqr                                  # 아래쪽 경계
high = q3 + 1.5 * iqr
print("q1:", q1, "/ q3:", q3, "/ IQR:", iqr)
print("바깥 경계:", low, "아래 또는", high, "위")
# 화면: q1: 20.0 / q3: 21.0 / IQR: 1.0
# 화면: 바깥 경계: 18.5 아래 또는 22.5 위

far_iqr = (cycle_time < low) | (cycle_time > high)    # | 는 "또는", 각 조건은 괄호로 감싸요
print("바깥 개수:", far_iqr.sum(), "/ 시점", tick[far_iqr])
# 화면: 바깥 개수: 3 / 시점 [14 18 20]

same_answer = np.array_equal(tick[far_iqr], tick[z_final > 3])    # 4-6에서 반복해서 찾은 답과 비교 (검산)
print("4-6의 마지막 답과 같나:", same_answer)
# 화면: 4-6의 마지막 답과 같나: True
# 사분위수는 반복 없이 한 번에 3개를 찾았고 반복해서 찾은 답과 같아요. 서로 다른 방법으로 같은 답이 나오면 믿을 만해요. 이게 검산이에요.
# 더 알아보기: 왜 하필 1.5 인지는 교재 16단원(이상치)에서 다뤄요.

# ▶ 4단계 기억: |Z| > 기준으로 튀는 값을 고르지만(20줄이라 3 과 2 를 같이 써요), 이상한 값은 표준편차를 키워 자기를 숨겨요. 평균과 중앙값이 크게 다르면 의심하고, 빼고 다시 재기를 반복하거나 사분위수로 검산해요. nan 자리는 "이상 아님"이 아니라 "판정 못 함"이에요.


# ############################################################
# 5단계. 흐름과 여러 센서
# ############################################################
print("\n\n" + "=" * 60 + "\n  " + '5단계. 흐름과 여러 센서' + "\n" + "=" * 60)  # (터미널 구분선)

# ------------------------------------------------------------
# 5-1. 이동평균 = 흐름 보기
# ------------------------------------------------------------
print("\n--- " + '5-1. 이동평균 = 흐름 보기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 시간 순서 데이터는 흐름도 중요해요. 이동평균 = 연속한 몇 개씩 묶어 평균을 내며 한 칸씩 옮겨 가는 거예요. (moving average)
#       np.convolve 는 "작은 창을 배열 위에 올리고 한 칸씩 밀면서 계산"해요. 창 [0.33 0.33 0.33] 은 세 값에 1/3 씩 곱해 더하니 평균이에요.
#       mode="valid" 는 "창이 상자 안에 온전히 들어가는 자리만 계산하라"는 뜻이에요.
# 예시: 달리기 [10, 20, 30, 40, 50] 을 3일씩 묶으면 20, 30, 40 이에요.
records = np.array([10, 20, 30, 40, 50])
window = np.ones(3) / 3                                      # [1. 1. 1.] 을 3으로 나눈 창 [0.33 0.33 0.33]
moving = np.convolve(records, window, mode="valid")          # 창을 한 칸씩 밀면서 3개씩 평균
print(moving)
# 화면: [20. 30. 40.]

moving_oil = np.convolve(oil_temperature, window, mode="valid")    # 오일온도 3개씩 이동평균 (원본은 5개씩인데 20줄이라 3개씩)
print("원본 앞 6개:", oil_temperature[:6])
print("이동평균 앞 6개:", moving_oil[:6])
# 화면: 원본 앞 6개: [35.3 35.4 35.4 35.4 35.3 35.3]
# 화면: 이동평균 앞 6개: [35.37 35.4  35.37 35.33 35.37 35.4 ]
# 원본은 35.3 ~ 35.5 로 0.1 씩 흔들리는데 이동평균은 거의 평평해요. 작은 흔들림이 지워져서 흐름이 보여요.

# ------------------------------------------------------------
# 5-2. 이동평균은 개수가 줄어요
# ------------------------------------------------------------
print("\n--- " + '5-2. 이동평균은 개수가 줄어요' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 창이 온전히 들어가는 자리만 계산하니 k 개씩 묶으면 (전체 개수 - k + 1) 개가 남아요. 시점과 짝을 맞출 때 조심해요.
# 예시: 5일치를 3일씩 묶으면 5 - 3 + 1 = 3개이고, 첫 묶음(1~3일)은 가운데인 2일째 값이에요.
print(records.size, moving.size)        # 5-1 예시의 원본 개수와 이동평균 개수
# 화면: 5 3

by_hand = oil_temperature[:3].mean()    # 손으로 앞 3개 평균
print("원본 개수:", oil_temperature.size, "→ 이동평균 개수:", moving_oil.size, "(20 - 3 + 1)")
print("이동평균 첫 값:", round(moving_oil[0], 3), "/ 손으로 앞 3개 평균:", round(by_hand, 3))
# 화면: 원본 개수: 20 → 이동평균 개수: 18 (20 - 3 + 1)
# 화면: 이동평균 첫 값: 35.367 / 손으로 앞 3개 평균: 35.367
# 첫 값은 가운데인 2번 시점의 값이에요. 이동평균을 시점(20개)과 그냥 짝지으면 18개와 20개라 안 맞고, 맞는 것처럼 보여도 2칸씩 어긋나요.

same_moving = np.convolve(records, window, mode="same")      # 더 알아보기: mode="same" 은 개수가 그대로 5개
print(same_moving)
# 화면: [10. 20. 30. 40. 30.]
# 대신 양 끝은 상자 밖을 0 으로 치고 계산해서 에러 없이 작게 나와요. 처음 10 은 (0+10+20)÷3, 마지막 30 은 (40+50+0)÷3 이에요.

# ------------------------------------------------------------
# 5-3. 이동평균은 급변을 뭉개요  (함정 5)
# ------------------------------------------------------------
print("\n--- " + '5-3. 이동평균은 급변을 뭉개요 (함정 5)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 이동평균은 들쭉날쭉을 줄여 흐름을 보여 주지만 수직으로 뛴 급변도 완만한 경사로 바꿔서, 이상 탐지에 쓰면 급변이 덜 걸려요.
# 예시: 넘어져서 크게 느렸던 날도 3일 평균에 섞이면 "조금 느린 날"로 보여요.
print("원본 뒤 6개:", oil_temperature[-6:])
print("이동평균 뒤 6개:", moving_oil[-6:])
# 화면: 원본 뒤 6개: [35.4 36.1 38.9 57.8 57.8 57.9]
# 화면: 이동평균 뒤 6개: [35.37 35.6  36.8  44.27 51.5  57.83]
# 원본은 38.9 에서 57.8 로 수직으로 뛰는데 이동평균은 36.8 -> 44.27 -> 51.5 -> 57.83 으로 완만한 경사예요.

z_moving = np.abs(moving_oil - moving_oil.mean()) / moving_oil.std()
print("원본 오일온도의 2시그마 밖:", (abs_z_oil > 2).sum(), "개")
print("이동평균의 2시그마 밖:", (z_moving > 2).sum(), "개")
print("원본 최댓값:", oil_temperature.max(), "/ 이동평균 최댓값:", round(moving_oil.max(), 3))
# 화면: 원본 오일온도의 2시그마 밖: 3 개
# 화면: 이동평균의 2시그마 밖: 2 개
# 화면: 원본 최댓값: 57.9 / 이동평균 최댓값: 57.833
# 원본은 3개인데 이동평균은 2개로 줄었어요. 급변이 뭉개져서 하나를 놓쳤어요.
# 주의: 이동평균은 흐름을 볼 때 쓰고, 이상 탐지는 원본으로 하세요.

# ------------------------------------------------------------
# 5-4. 차분 = 바로 앞 값과의 차이
# ------------------------------------------------------------
print("\n--- " + '5-4. 차분 = 바로 앞 값과의 차이' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 차분 = 바로 앞 값과의 차이(두 번째 - 첫 번째, 세 번째 - 두 번째 ...)로 np.diff 로 구해요. 값이 아니라 변화량을 봐서
#       이동평균이 뭉개는 급변을 바로 잡아요. 개수가 하나 줄어요(20개 사이의 차이는 19개).
# 예시: 100, 100, 100, 150, 150 은 "어제보다 얼마나 변했나"로 적으면 0, 0, 50, 0 이라 변한 날이 바로 튀어나와요.
weights = np.array([100, 100, 100, 150, 150])
changes = np.diff(weights)              # 바로 앞 값과의 차이 (4개)
print(changes)
# 화면: [ 0  0 50  0]

gap = np.diff(oil_temperature)
print("원본 개수:", oil_temperature.size, "→ 차분 개수:", gap.size)
print("차분 뒤 5개:", gap[-5:])
# 화면: 원본 개수: 20 → 차분 개수: 19
# 화면: 차분 뒤 5개: [ 0.7  2.8 18.9  0.   0.1]

position = gap.argmax()        # cycle[칸 번호] 와 cycle[칸 번호 + 1] 이 "어느 시점에서 어느 시점으로" 오른 건지 알려 줘요
print("가장 크게 오른 곳:", round(gap.max(), 1), "/ 시점", cycle[position], "→", cycle[position + 1])
# 화면: 가장 크게 오른 곳: 18.9 / 시점 17 → 18

is_big_change = np.abs(gap) > 1     # 1 보다 크게 변한 곳 (cycle[:-1] 은 마지막 하나를 뺀 시점, 차분이 19개라 맞춰요)
print("1 보다 크게 변한 곳 개수:", is_big_change.sum(), "/ 시점", cycle[:-1][is_big_change])
# 화면: 1 보다 크게 변한 곳 개수: 2 / 시점 [16 17]
# 시점 16 → 17, 17 → 18 두 군데예요. 18, 19, 20 은 이미 높아진 뒤라 더 안 변해서 안 걸려요.
# 그래서 둘을 같이 써요. 차분은 고장이 시작된 순간을, Z점수는 고장이 이어지는 구간을 보여 줘요.

# ------------------------------------------------------------
# 5-5. 차분의 부호는 방향이에요 (냉각효율)
# ------------------------------------------------------------
print("\n--- " + '5-5. 차분의 부호는 방향이에요 (냉각효율)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 절댓값은 "변했다"까지만, 부호는 "어느 쪽으로"까지 알려 줘요. (+ 는 올라감, - 는 내려감)
# 예시: 기록 [100, 100, 50] 의 차분은 [0, -50] 이라 - 는 내려갔다는 뜻이에요.
gap_efficiency = np.diff(cooling_efficiency)
print("차분 뒤 5개:", gap_efficiency[-5:])
# 화면: 차분 뒤 5개: [ -0.3   0.  -25.8  -0.1   0. ]

position_down = gap_efficiency.argmin()       # 가장 크게 내린 곳은 min 과 argmin
print("가장 크게 내린 곳:", round(gap_efficiency.min(), 1), "/ 시점", cycle[position_down], "→", cycle[position_down + 1])
# 화면: 가장 크게 내린 곳: -25.8 / 시점 17 → 18
# 오일온도가 +18.9 오른 같은 순간(17 → 18)에 냉각효율은 -25.8 내려갔어요. 3-8에서 본 변화가 언제 시작됐는지 보여요.
# 다만 "전력은 그대로인데 냉각효율이 떨어졌다"는 숫자를 보고 한 해석이에요. 데이터에 고장 원인이 적혀 있지는 않아요.

# ------------------------------------------------------------
# 5-6. 차분을 되돌려 검산하기 (cumsum)
# ------------------------------------------------------------
print("\n--- " + '5-6. 차분을 되돌려 검산하기 (cumsum)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 차분을 앞에서부터 차례로 더하면(누적합, np.cumsum) 원본으로 돌아와요. [1, 2, 3] 의 cumsum 은 [1, 3, 6] 이에요.
#       되돌려서 원본과 같으면 차분을 제대로 낸 거예요.
#       np.concatenate 는 두 상자를 한 줄로 이어요(맨 앞에 0 을 붙이는 데 써요).
#       np.allclose 는 "아주 작은 소수 오차는 같다고 봐 주는" 비교라 소수 계산에서 == 대신 써요.
# 예시: 100 에서 시작해 [0, 0, 50, 0] 씩 늘었다면 100, 100, 100, 150, 150 이에요.
weights = np.array([100, 100, 100, 150, 150])
changes = np.diff(weights)
total_changes = np.cumsum(changes)                                # 차분을 앞에서부터 차례로 더해요 [0, 0, 50, 50]
back = weights[0] + np.concatenate([[0], total_changes])          # 맨 앞에 0 을 붙이고(첫 값엔 더할 차이가 없어요) 첫 값 100 을 더해요
print("누적합:", total_changes)
print("되돌린 것:", back)
# 화면: 누적합: [ 0  0 50 50]
# 화면: 되돌린 것: [100 100 100 150 150]

total_gap = np.cumsum(gap)
back_oil = oil_temperature[0] + np.concatenate([[0.0], total_gap])
print("되돌린 앞 5개:", back_oil[:5])
print("원본     앞 5개:", oil_temperature[:5])
print("전부 같나:", np.allclose(back_oil, oil_temperature))
# 화면: 되돌린 앞 5개: [35.3 35.4 35.4 35.4 35.3]
# 화면: 원본     앞 5개: [35.3 35.4 35.4 35.4 35.3]
# 화면: 전부 같나: True

# ------------------------------------------------------------
# 5-7. nan 이 있으면 차분이 더 망가져요
# ------------------------------------------------------------
print("\n--- " + '5-7. nan 이 있으면 차분이 더 망가져요' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: nan 하나는 앞 값과의 차이, 뒤 값과의 차이 두 곳에 쓰여서 빈 칸 하나가 차분을 둘 망쳐요.
#       이동평균은 더 번져요(k개씩 묶으면 nan 하나가 최대 k 자리를 망쳐요).
# 예시: [10, ???, 30] 의 차분은 [(???-10), (30-???)] 라 둘 다 모름이에요.
records = np.array([10, np.nan, 30])
print(np.diff(records))
# 화면: [nan nan]

gap_vibration = np.diff(vibration)
print("원본의 nan 개수:", np.isnan(vibration).sum(), "/ 차분의 nan 개수:", np.isnan(gap_vibration).sum())
# 화면: 원본의 nan 개수: 3 / 차분의 nan 개수: 6
# nan 3개가 차분에서 6개가 됐어요. 그래서 결측을 먼저 처리한 다음 차분이나 이동평균을 계산해요.
# 순서: 읽기 -> 결측 확인 -> 결측 처리 -> 자 맞추기 -> 이상 탐지·흐름 보기
# (결측 처리하는 법은 교재 15단원에서 다뤄요. 이 파일에서는 건너뛰며 재기만 했어요.)

# ------------------------------------------------------------
# 5-8. 센서 셋의 Z점수표 만들기
# ------------------------------------------------------------
print("\n--- " + '5-8. 센서 셋의 Z점수표 만들기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 센서 하나로만 판단하면 가끔 엉뚱한 경보(거짓 경보)가 울려요. 그래서 센서 여러 개의 판정을 시점별로 모아 "이 시점이 수상한가"를 정해요.
#       먼저 결측 없는 센서 셋(오일온도, 냉각효율, 냉각파워)을 표 한 장으로 합치고 열마다 Z점수를 한 번에 만들어요. (진동은 결측이 있어서 뺐어요)
# 예시: 세 과목 점수표는 과목마다 평균과 표준편차가 달라도 열마다 Z점수로 바꾸면 한 표에서 비교할 수 있어요.
scores = np.array([[90, 70], [80, 50]])        # 줄이 학생, 칸이 과목
average = scores.mean(axis=0)                  # 열마다 평균 [85, 60]
spread = scores.std(axis=0)                    # 열마다 표준편차 [5, 10]
z_table = (scores - average) / spread          # 각 칸에서 자기 열의 평균을 빼고 자기 열의 표준편차로 나눠요
print(z_table)
# 화면: [[ 1.  1.]
# 화면:  [-1. -1.]]

three = np.column_stack([oil_temperature, cooling_efficiency, cooling_power])
average_three = three.mean(axis=0)
spread_three = three.std(axis=0)
z_three = np.abs((three - average_three) / spread_three)        # np.abs 로 부호를 떼요
print("모양:", z_three.shape)
print("뒤 4줄:")
print(z_three[-4:])
# 화면: 모양: (20, 3)
# 화면: 뒤 4줄:
# 화면: [[0.01 0.41 0.3 ]
# 화면:  [2.37 2.37 0.74]
# 화면:  [2.37 2.38 0.42]
# 화면:  [2.38 2.38 0.16]]
# 칸마다 "평균에서 표준편차 몇 개만큼 떨어졌나"가 들어 있어요. 열 순서는 오일온도, 냉각효율, 냉각파워예요.
# 이 표에서 본 20줄 3칸 Z점수표를 5-9부터 계속 써요.

# ------------------------------------------------------------
# 5-9. 센서별로 몇 번 걸렸나 (axis=0)
# ------------------------------------------------------------
print("\n--- " + '5-9. 센서별로 몇 번 걸렸나 (axis=0)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: Z점수표에 기준선(2)을 그으면 True/False 만 있는 bool 표가 돼요. True 는 1, False 는 0 으로 세서 .sum() 이 True 의 개수예요.
#       .sum(axis=0) 은 열마다 더하니 "이 센서가 몇 번 걸렸나"예요. 줄이 20개뿐이라 임계값은 2 로 해요(4-1과 같은 이유).
# 예시: 과목별 합격(True)·불합격(False) 표를 세로로 세면 "과목별 합격자 수"예요.
passed = np.array([[True, False], [True, True], [False, True]])    # 학생 3명, 과목 2개
print(passed.sum(axis=0))                                          # 과목마다 합격자 수
# 화면: [2 2]

hits = z_three > 2                                                 # 2 보다 큰 칸이 True
print("모양:", hits.shape, "/ 종류:", hits.dtype)
print("센서별로 몇 개 걸렸나:", hits.sum(axis=0))
# 화면: 모양: (20, 3) / 종류: bool
# 화면: 센서별로 몇 개 걸렸나: [3 3 2]

print("오일온도 걸린 시점:", cycle[hits[:, 0]])        # hits[:, 0] 은 모든 줄의 0번 칸 (1-5에서 봤어요)
print("냉각효율 걸린 시점:", cycle[hits[:, 1]])
print("냉각파워 걸린 시점:", cycle[hits[:, 2]])
# 화면: 오일온도 걸린 시점: [18 19 20]
# 화면: 냉각효율 걸린 시점: [18 19 20]
# 화면: 냉각파워 걸린 시점: [ 8 13]
# 오일온도와 냉각효율은 [18 19 20] 인데 냉각파워만 엉뚱한 8, 13 을 가리켜요. 둘은 status 가 0 인 정상 사이클이에요.
# 이런 것을 거짓 경보(false alarm)라고 해요. 이상이 아닌데 이상이라고 알리는 거예요. 전력은 고장과 상관없이 흔들리기만 하는 센서예요.
# 값이 많으면 몇 개는 2시그마를 넘어요. 센서 하나만 믿으면 이걸 고장으로 보고하게 돼요.

# ------------------------------------------------------------
# 5-10. 시점별로 몇 개 센서가 걸렸나 (axis=1, any, all)
# ------------------------------------------------------------
print("\n--- " + '5-10. 시점별로 몇 개 센서가 걸렸나 (axis=1, any, all)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 같은 sum 을 .sum(axis=1) 로 하면 가로로 더해 "이 시점에 센서가 몇 개 걸렸나"(votes, 표)예요.
#       몇 개 이상 걸려야 이상으로 볼지 정할 수 있어요. any = "하나라도 True 인가", all = "전부 True 인가"예요.
# 예시: 심판 셋이 깃발을 들 때 한 명만 들어도 반칙이면 억울한 반칙이 생기고, 셋 다 들어야 반칙이면 놓치는 순간이 생겨서 "둘 이상"으로 정해요.
judges = np.array([[True, True, False], [True, False, False], [False, False, False]])   # 시점 3개, 심판 3명
votes = judges.sum(axis=1)             # 가로로 더해서 시점마다 깃발 든 심판 수 [2 1 0]
print(votes)
print(votes >= 2)                      # 둘 이상 든 시점만 True
# 화면: [2 1 0]
# 화면: [ True False False]

votes = hits.sum(axis=1)
print("시점별 걸린 센서 수 뒤 10개:", votes[-10:])
print("한 개라도 걸린 시점:", (votes >= 1).sum(), "개", cycle[votes >= 1])
print("두 개 이상 걸린 시점:", (votes >= 2).sum(), "개", cycle[votes >= 2])
print("세 개 다 걸린 시점:", (votes == 3).sum(), "개", cycle[votes == 3])
# 화면: 시점별 걸린 센서 수 뒤 10개: [0 0 1 0 0 0 0 2 2 2]
# 화면: 한 개라도 걸린 시점: 5 개 [ 8 13 18 19 20]
# 화면: 두 개 이상 걸린 시점: 3 개 [18 19 20]
# 화면: 세 개 다 걸린 시점: 0 개 []

print("any 로 세면:", hits.any(axis=1).sum(), "/ all 로 세면:", hits.all(axis=1).sum())
# 화면: any 로 세면: 5 / all 로 세면: 0
# 한 개라도(any)면 5개(8, 13 이 섞여요), 두 개 이상이면 3개, 세 개 다(all)면 0개예요. 전력이 고장 때 조용했기 때문이에요.
# 거짓 경보는 센서마다 따로 나서, 동시에 걸리기를 요구하면 걸러져요. any 와 all 사이에 "몇 개 이상"이라는 기준을 둘 수 있어요.

# ------------------------------------------------------------
# 5-11. 정답 칸(status)과 맞춰 채점하기
# ------------------------------------------------------------
print("\n--- " + '5-11. 정답 칸(status)과 맞춰 채점하기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: status 를 안 보고 센서 숫자만으로 만든 규칙이 맞았는지, 이제 정답 칸과 맞춰 채점해요. np.array_equal 은 "두 상자가 완전히 같나?"예요.
# 예시: 내가 푼 답과 정답지를 나란히 놓고 맞춰 봐요.
my_answer = np.array([3, 4, 5])
correct = np.array([3, 4, 5])
print(np.array_equal(my_answer, correct))
# 화면: True

print("status 가 1 인 시점:", cycle[status == 1])
print("두 개 이상 걸린 시점:", cycle[votes >= 2])
print("똑같나:", np.array_equal(cycle[status == 1], cycle[votes >= 2]))
print("한 개라도 기준이면:", cycle[votes >= 1], "<- 거짓 경보 둘이 더 붙어요")
# 화면: status 가 1 인 시점: [18 19 20]
# 화면: 두 개 이상 걸린 시점: [18 19 20]
# 화면: 똑같나: True
# 화면: 한 개라도 기준이면: [ 8 13 18 19 20] <- 거짓 경보 둘이 더 붙어요
# 똑같아요(True). 이 규칙은 status 를 안 쓰고 센서 숫자만으로 만들었어요(3-2에서는 보기만 했어요).
# 주의: 결과를 너무 크게 믿지 않도록 세 가지를 기억하세요.
#   1) 20줄짜리이고 고장이 맨 끝 3줄에 몰려 있는 쉬운 데이터예요.
#   2) 임계값 2 는 사람이 정한 값이에요. 4-7처럼 기준을 바꿔서도 확인해 보세요.
#   3) 고장이 난 뒤의 데이터에서 찾았어요. 이것은 "탐지"이고, 일어나기 전에 맞히는 "예측"과 달라요.

# ------------------------------------------------------------
# 5-12. 가장 수상한 시점 하나만 고르기
# ------------------------------------------------------------
print("\n--- " + '5-12. 가장 수상한 시점 하나만 고르기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: votes 는 걸린 "개수"를 세고, score 는 Z점수의 "크기"를 더해요. votes 가 같은 두 시점 중 어느 쪽이 더 심한지는 score 로 가려요.
#       score 는 센서 셋을 같은 무게로 더해요. 무게를 다르게 주려면 현장의 판단이 필요해요.
# 예시: 과목 Z점수를 다 더한 값이 제일 큰 학생이 "가장 두드러진 학생"이에요.
z_sum = np.array([[1, 2], [3, 4], [0, 1]])     # 3줄 2칸 표
score = z_sum.sum(axis=1)                      # 가로로 더해요 [3 7 1]
print(score)
print(score.argmax())                          # 가장 큰 값(7)의 줄 번호
# 화면: [3 7 1]
# 화면: 1

score = z_three.sum(axis=1)                    # 시점별로 세 센서의 Z점수를 더해요
print("가장 큰 합:", round(score.max(), 3), "/ 그 시점", cycle[score.argmax()])
print("가장 작은 합:", round(score.min(), 3), "/ 그 시점", cycle[score.argmin()])
# 화면: 가장 큰 합: 5.477 / 그 시점 18
# 화면: 가장 작은 합: 0.721 / 그 시점 17
# 가장 수상한 시점과 가장 조용한 시점이 나왔어요. 가장 조용한 시점은 세 센서가 다 평소 값이에요.

# ------------------------------------------------------------
# 5-13. NumPy 는 정말 빠른가 (시간 재기)
# ------------------------------------------------------------
print("\n--- " + '5-13. NumPy 는 정말 빠른가 (시간 재기)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: for 문과 NumPy 의 속도를 직접 재 봐요. time.perf_counter() 는 시간을 정밀하게 재 주고, 재기 전과 후에 한 번씩 불러 차이를 보면 돼요.
# 예시: 100칸을 한 칸씩 걸어서 세는 것(for 문)과, 100칸이 한 묶음으로 쓰인 표를 한 번에 보는 것(NumPy)의 차이예요.
big = np.arange(1000000, dtype=float)            # arange 는 0, 1, 2, ... 를 차례로 만들어요. 백만 개
start = time.perf_counter()                      # 스톱워치 시작
total_loop = 0.0
for value in big:
    total_loop += value * 2                      # 백만 개를 하나씩 두 배로 해서 더해요 (+= 는 "더해서 다시 넣기")
end = time.perf_counter()                        # 스톱워치 끝
loop_time = end - start

start = time.perf_counter()
doubled = big * 2                                # 같은 계산을 NumPy 로: 백만 개를 한꺼번에 두 배로
total_np = doubled.sum()
end = time.perf_counter()
np_time = end - start

print("for 문:", round(loop_time, 4), "초")
print("NumPy:", round(np_time, 4), "초")
print("몇 배:", round(loop_time / np_time, 1), "배")
print("두 결과가 같나:", total_loop == total_np)
# 화면: (실행할 때마다 달라요) 예)
#   for 문: 0.6763 초
#   NumPy: 0.0097 초
#   몇 배: 69.4 배
#   두 결과가 같나: True
# 배수와 "두 결과가 같나: True"(빠른 쪽도 같은 답)만 보세요.
# 더 알아보기: for 문은 파이썬이 백만 번 한 걸음씩 계산하고, NumPy 는 백만 개를 C 언어로 만든 계산 부분에 한 번에 넘겨서 걸음 수가 크게 줄어요.

# ▶ 5단계 기억: 이동평균(convolve)은 흐름용이라 개수가 줄고 급변을 뭉개니 이상 탐지는 원본으로 해요. 차분(diff)은 급변이 시작된 순간과 방향을 잡아요. 센서 하나는 거짓 경보가 나니 시점별로 몇 개가 걸렸나(sum(axis=1))로 정하고, 정답 칸은 마지막에 채점용으로 써요. 값이 많을수록 NumPy 가 for 문보다 훨씬 빨라요.

# ------------------------------------------------------------
# [실습 ②] 실린더압력에서 이상 시점 찾기  (4~5단계 복습: 4-4 ~ 5-4)
# ------------------------------------------------------------
print("\n--- " + '[실습 ②] 실린더압력에서 이상 시점 찾기 (4~5단계 복습: 4-4 ~ 5-4)' + " " + "-" * 20)  # (터미널 구분선)
# 할 일: 다이캐스팅의 실린더압력(cylinder_pressure)으로 4-4 ~ 5-4를 다시 해 보세요.
#       ① 평균, 표준편차, 중앙값을 보세요.
#       ② Z점수 절댓값이 3 을 넘는 개수와 2 를 넘는 개수(와 그 시점)를 보세요.
#       ③ 2시그마 밖을 뺀 나머지로 평균과 표준편차를 다시 재세요.
#       ④ ③의 평균·표준편차로 Z점수가 3 을 넘는 시점을 다시 찾으세요.
#       ⑤ 차분으로 가장 크게 오른 곳과 내린 곳을 찾고, 100 이상 변한 곳을 세세요.
#       ⑥ 시점, 실린더압력, 1차 Z점수, 다시 잰 Z점수를 한 표로 합쳐 data 폴더에 저장하세요.
# 힌트: ① 3-6 np.mean, np.std 와 4-4 np.median  ② 4-4의 z 식과 (z > 3).sum()  ③ 4-5의 keep = z <= 기준
#       ④ 나누는 평균·표준편차만 바뀌고 비교하는 값은 전체 20개  ⑤ 5-4의 np.diff, argmax, argmin
#       ⑥ 1-4의 column_stack 과 np.savetxt(주소, 표, delimiter=",", header="열 이름들", comments="", fmt="%.3f", encoding="utf-8-sig")
#          (header 는 맨 윗줄 열 이름, fmt="%.3f" 는 소수 3자리, comments="" 를 빼면 열 이름 줄 맨 앞에 "# " 가 붙어요)
average_cyl = np.mean(cylinder_pressure)
spread_cyl = np.std(cylinder_pressure)
median_cyl = np.median(cylinder_pressure)
print("① 평균:", round(average_cyl, 4), "/ 표준편차:", round(spread_cyl, 4), "/ 중앙값:", median_cyl)
# 화면: ① 평균: 200.0 / 표준편차: 37.8325 / 중앙값: 215.5

z_cyl = np.abs(cylinder_pressure - average_cyl) / spread_cyl
print("② 3시그마 밖:", (z_cyl > 3).sum(), "개")
print("   2시그마 밖:", (z_cyl > 2).sum(), "개 / 시점", tick[z_cyl > 2])
# 화면: ② 3시그마 밖: 0 개
# 화면:    2시그마 밖: 3 개 / 시점 [14 18 20]

keep_cyl = z_cyl <= 2                                   # 2시그마 안쪽 칸만 True
average_cyl2 = np.mean(cylinder_pressure[keep_cyl])
spread_cyl2 = np.std(cylinder_pressure[keep_cyl])
print("③ 남은 개수:", keep_cyl.sum(), "/ 평균:", round(average_cyl2, 4), "/ 표준편차:", round(spread_cyl2, 4))
# 화면: ③ 남은 개수: 17 / 평균: 215.8824 / 표준편차: 1.3232

z_cyl2 = np.abs(cylinder_pressure - average_cyl2) / spread_cyl2
print("④ 다시 잰 값으로 3시그마 밖:", (z_cyl2 > 3).sum(), "개 / 시점", tick[z_cyl2 > 3])
print("   그 시점의 실린더압력:", cylinder_pressure[z_cyl2 > 3])
# 화면: ④ 다시 잰 값으로 3시그마 밖: 3 개 / 시점 [14 18 20]
# 화면:    그 시점의 실린더압력: [108. 112. 110.]

gap_cyl = np.diff(cylinder_pressure)
up = gap_cyl.argmax()
down = gap_cyl.argmin()
print("⑤ 가장 크게 오른 곳:", gap_cyl.max(), "/ 시점", tick[up], "→", tick[up + 1])
print("   가장 크게 내린 곳:", gap_cyl.min(), "/ 시점", tick[down], "→", tick[down + 1])
print("   100 이상 변한 곳:", (np.abs(gap_cyl) > 100).sum(), "개")
# 화면: ⑤ 가장 크게 오른 곳: 108.0 / 시점 14 → 15
# 화면:    가장 크게 내린 곳: -109.0 / 시점 13 → 14
# 화면:    100 이상 변한 곳: 5 개

report = np.column_stack([tick, cylinder_pressure, z_cyl, z_cyl2])
save_path = os.path.join(folder, "data", "03_실린더압력_Z점수.csv")      # savetxt 는 상자를 CSV 로 저장해요
np.savetxt(save_path, report, delimiter=",", header="시점,실린더압력,Z1차,Z재계산", comments="", fmt="%.3f", encoding="utf-8-sig")
print("⑥ 저장: data/03_실린더압력_Z점수.csv")
# 화면: ⑥ 저장: data/03_실린더압력_Z점수.csv
# 3시그마로 0개가 나오면 "이상이 없다"가 아니라 "자를 의심하라"예요. ②의 0개와 ④의 3개에서 달라진 건 나누는 표준편차뿐이에요.
# 4-4는 위로 튄 값, 이번에는 아래로 떨어진 값(평소 214 근처인데 108~112)인데 결과는 같아요.
# 그 셋이 표준편차를 키워서 자기를 숨겼어요. Z점수는 절댓값이라 방향을 가리지 않아요.
# 검산: ④로 찾은 3개(14, 18, 20)는 차분이 크게 내려간 자리(13 → 14, 17 → 18, 19 → 20) 바로 뒤예요.


# ============================================================
# 오늘 배운 것 한눈에 보기
# ============================================================
#   쓰는 법                                      하는 일                    예시 결과
#   np.loadtxt(파일, delimiter=",", skiprows=1, usecols=칸)   숫자 열 읽기   빈 칸이 있으면 에러
#   np.genfromtxt(파일, delimiter=",", skip_header=1)         빈 칸은 nan   [70. nan 90.]
#   encoding="utf-8-sig"                         BOM 떼고 읽기              글자 수 6 → 5
#   np.column_stack([a, b])                      세로 칸으로 합치기         (3,) 두 개 → (3, 2)
#   np.vstack([a, b]) / np.hstack([a, b])        줄로 쌓기 / 한 줄로 잇기   (2, 3) / (6,)
#   표.mean(axis=0) / axis=1                     열마다 / 행마다            [85. 60.] / [80. 65.]
#   np.isnan(상자)                               nan 이면 True              [False False True]
#   np.nanmean(상자)                             빈칸 빼고 평균             np.nanmean([70, 80, nan]) → 75.0
#   (값 - 최솟값) / (최댓값 - 최솟값)            정규화(0~1)                [10, 20, 30, 50] → [0. 0.25 0.5 1.]
#   np.clip(상자, 0, 100)                        범위 안으로 묶기           [-5 50 150] → [0 50 100]
#   (값 - 평균) / 표준편차                       표준화 = Z점수             (90 - 70) / 10 → 2.0
#   np.std(상자)                                 보통 떨어진 정도           np.std([68, 72, 68, 72]) → 2.0
#   np.abs(Z) > 3                                3시그마 밖 고르기          온도에서 25 하나(기준 2)
#   상자.argmax() / argmin()                     가장 큰 / 작은 값의 자리   [70 95 80] → 1
#   np.percentile(상자, [25, 75])                사분위수(q1, q3)           [10..80, 1000] → 30, 70
#   np.convolve(상자, np.ones(k)/k, mode="valid")  이동평균                 [10..50] → [20. 30. 40.]
#   np.diff(상자)                                바로 앞 값과의 차이        [100 100 100 150 150] → [0 0 50 0]
#   np.cumsum(상자)                              차례로 더하기              [1, 2, 3] → [1 3 6]
#   표.sum(axis=0) / axis=1                      센서별 / 시점별 True 개수  [[T F][T T][F T]] → [2 2]
#   .any() / .all()                              하나라도 / 전부 True 인가
#   time.perf_counter()                          시간 재기

# ============================================================
# 따라 해 보기 (먼저 스스로 해 보세요)
# ============================================================
# 문제 1. 두 상자 [60, 80, np.nan] 과 [1, 2, 3] 을 np.column_stack 으로 합친 뒤,
#        열마다 nan 이 몇 개인지 세고, nan 을 빼고 열마다 평균을 구해 보세요.
test_scores = np.array([60, 80, np.nan])
test_numbers = np.array([1, 2, 3])
test_table = np.column_stack([test_scores, test_numbers])
print(np.isnan(test_table).sum(axis=0))
print(np.nanmean(test_table, axis=0))
# 화면: [1 0]
# 화면: [70.  2.]

# 문제 2. 평균 50, 보통 거리 5 인 반에서 내 점수가 60점이에요. Z점수는?
difference = 60 - 50
z_score = difference / 5
print(z_score)
# 화면: 2.0
