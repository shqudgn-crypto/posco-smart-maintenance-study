# [이 파일 전체 흐름]
#   0~3  : 센서 열을 하나씩 읽고 -> 한 덩어리(2차원 배열)로 합치기
#   4~6  : 빈 칸(nan)이 있는 파일 다루기
#   7~9  : 센서마다 단위가 달라서 -> 표준화 -> Z-score 로 이상 고르기
#   10~11: 이상치가 평균을 끌어당겨 숨는 문제 -> 반복 제거, IQR 로 검산
# 공장 비유: 모터 온도가 평소 60도 근처인데 갑자기 95도 -> 이런 "튀는 값"을 숫자로 찾는 게 목표.

# os   = 파일 경로·폴더를 다루는 표준 도구
# time = 시간 관련 도구 (이 파일에선 실제로 안 쓰임)
# np   = numpy 를 짧게 부르는 별명. 숫자 배열 계산 전용 도구
import os
import time
import numpy as np


def dp(name):
    """
    실행 위치가 어디든 data 폴더를 찾아주는 작은 도우미 함수

    "data/17_열처리.csv" 지금 있는 폴더 아래의 data를 뜻함.
    그래서 터미널이 어느 폴더에 서있느냐에 따라 같은 코드가 되기도 하고
    FileNotFoundError가 되기도 한다.
    폴더배치 posco_bootcamp_2/data 밑에 있음
    """
    # __file__ = 지금 이 .py 파일의 경로. here = 이 파일이 들어 있는 폴더
    here = os.path.dirname(os.path.abspath(__file__))
    # 후보 경로 3곳을 차례로 확인 -> 처음 존재하는 곳을 돌려줌
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


# DIE  = 다이캐스팅 설비 센서 파일 (열 이름 한글)
# COOL = 유압 냉각기 센서 파일 (열 이름 영어, 빈 칸 있음)
DIE = dp("11_diecasting_series.csv")
COOL = dp("11_hydraulic_cooler.csv")
# OUT = 결과물 저장 폴더. makedirs(..., exist_ok=True) -> 없으면 만들고, 있으면 그냥 넘어감
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "03_NumPy_이상탐지"
)

OUT_SHOW = "outputs/03_NumPy_이상탐지"
os.makedirs(OUT, exist_ok=True)


# ===============================================
# 0.오늘 쓰는 두 파일 - 열 이름이 한쪽은 한글, 한쪽은 영어
# ===============================================
# [이 섹션에서 배우는 것]
#   파일 첫 줄(헤더)을 직접 열어 보고, 눈에 안 보이는 글자(BOM)가 숨어 있는지 확인함.
#   BOM = 파일 맨 앞에 붙는 보이지 않는 표식 '﻿'. 이게 붙으면 첫 칸이 '﻿cycle' 이 되어 'cycle' 로 찾으면 안 잡힘.
#   -> 열 이름으로 찾을 때 "분명 있는데 없다고 나오는" 버그의 원인이 됨.
# 분석을 시작하기 전에 파일의 첫 줄(열 이름)부터 봅니다.
# 헤더 = 표의 첫 줄
print("=" * 60)
print("[0] 오늘 쓰는 파일 두 개의 첫 줄")

# open(...).readline() = 파일에서 딱 한 줄만 읽기
# .strip() = 줄 끝의 줄바꿈('\n')·공백을 떼기
head_die = open(DIE, encoding="utf-8").readline().strip()
head_cool = open(COOL, encoding="utf-8").readline().strip()
print("    다이캐스팅 열 이름:", head_die)
# .split(",") = 쉼표 기준으로 잘라 리스트로. [1:] = 0번(첫 칸)은 빼고 나머지
# 예) "a,b,c".split(",") -> ['a', 'b', 'c'] ,  [1:] -> ['b', 'c']
print("    유압쿨러   열 이름:", head_cool.split(",")[1:])
print()
# repr = 값을 "있는 그대로" 보여 줌. 숨은 글자도 '﻿' 처럼 드러남
# 실행 결과) 다이캐스팅 '시점' / 유압쿨러 '﻿cycle'  <- 쿨러 쪽에 BOM 이 붙어 있음
print("[0-1] 첫 칸을 repr 로 다시 - 눈에 안 보이는 글자가 있는지")
print("    다이캐스팅 첫 칸:", repr(head_die.split(",")[0]))
print("    유압쿨러   첫 칸:", repr(head_cool.split(",")[0]))

print()
# utf-8-sig = "utf-8 로 읽되, 맨 앞에 BOM 이 있으면 떼어 줘" 라는 뜻
# 실행 결과) 'cycle' / 글자 수 6 -> 5  (BOM 한 글자가 빠짐)
print("[0-2] encoding='utf-8-sig' 로 읽으면")
head_fix = open(COOL, encoding="utf-8-sig").readline().strip()
print("    유압쿨러   첫 칸:", repr(head_fix.split(",")[0]))
print(
    "    글자 수 비교    :",
    len(head_cool.split(",")[0]),
    "->",
    len(head_fix.split(",")[0]),
)


# ====================================================
# 1. 센서를 따로 들면 변수가 네 개 - column_stack 으로 하나로
# ====================================================
# [이 섹션에서 배우는 것]
#   센서 열을 하나씩 1차원 배열로 읽은 뒤, column_stack 으로 (행=시점, 열=센서) 표 하나로 합침.
#   표 하나가 되면 "센서별 평균" 같은 계산이 axis 한 번으로 끝남.
# 02 단원에서는 파일 전체를 한 번에 읽어 (40,5)를 얻었습니다.
# 오늘은 일부러 반대로 시작합니다. 센서를 하나씩 따로 읽어 보겠습니다.
# 현장에서 실제로 이렇게 됩니다 - 센서마다 파일이 따로 오거나, 필요한 열만
# 하나씩 꺼내 쓰다가 변수가 다섯 개, 열 개로 늘어납니다.
#
tick = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=0, encoding="utf-8-sig")
ct = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=1, encoding="utf-8-sig")
cyl = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=2, encoding="utf-8-sig")
inj = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=3, encoding="utf-8-sig")
clamp = np.loadtxt(DIE, delimiter=",", skiprows=1, usecols=4, encoding="utf-8-sig")
# ★ 위 다섯 줄은 같은 파일을 ★다섯 번 읽습니다. 손잡이를 하나씩 보면 -
#   np.loadtxt(DIE, ...)   "이 파일을 숫자 표로 읽어 줘"
#   delimiter=","          칸을 나누는 글자는 쉼표
#   skiprows=1             첫 줄(열 이름)은 숫자가 아니니 건너뛰어라
#   usecols=0              ★0번 칸만 읽어라   <- 줄마다 이 숫자만 다릅니다
#   encoding="utf-8-sig"   한글로 읽고, 맨 앞에 BOM 이 있으면 떼라
#   ★ usecols 가 0·1·2·3·4 로 바뀌는 게 전부입니다. 그래서 변수가 다섯 개가 됐어요.
#     파일을 다섯 번 읽는 건 낭비지만, "따로 들면 이렇게 된다" 를 보여 주는 자리입니다.
# [:3] = 앞에서 3개만 잘라 보기. shape (50,) = 값 50개짜리 1차원
# 실행 결과) 사이클타임 앞 3개: [20.7 20.6 20.9] / shape (50,)
print("    사이클타임 앞 3개:", ct[:3], "/ shape", ct.shape)
print("    실린더압력 앞 3개:", cyl[:3], "/ shape", cyl.shape)
print("    주조압력   앞 3개:", inj[:3], "/ shape", inj.shape)
print("    형체력     앞 3개:", clamp[:3], "/ shape", clamp.shape)
print("    변수 4개 · 전부 1차원 · 각각 ndim", ct.ndim)

# 이 네 개를 하나로 합칩니다.
# column_stack = 1차원 배열 여러 개를 칸(열)으로 세워
# 2차원 배열 하나로 만드는 함수입니다. column이 "열"이고 stack이 "쌓기" 이름 그대로
# 괄호가 두 겹인 걸 조심하세요 - np.column_stack([a,b,c])
# 대괄호로 한 번 묶어서 "이 목록을 합쳐" 라고 해줘야 함.
#   예) [1,2,3] 과 [10,20,30] -> [[1,10],[2,20],[3,30]]  (3행 2열)

print()
print("[1-1] column_stack 으로 네 개를 한 덩어리로")
sensors = np.column_stack([ct, cyl, inj, clamp])
names = ["사이클타임", "실린더압력", "주조압력", "형체력"]
# shape (50, 4) = 50줄(시점) x 4칸(센서), ndim 2 = 2차원, size 200 = 값 총 개수
print("    shape:", sensors.shape, "/ ndim", sensors.ndim, "/ size", sensors.size)
print("    앞 3줄:")
print(sensors[:3])
print("    검산: 50 x 4 =", 50 * 4, "/ size", sensors.size)
# sensors[:, 0] = "모든 줄(:)의 0번 칸" = 첫 번째 열 통째로
# np.array_equal(a, b) = 두 배열이 모양·값까지 완전히 같으면 True
print("    0번 열이 사이클타임과 같나:", np.array_equal(sensors[:, 0], ct))

# 합쳤으니 02단원의 axis 가 바로 쓸모가 생깁니다.
# axis=0 = 위아래(줄 방향)로 훑어서 -> 열마다 결과 1개. 센서 4개니까 결과도 4개
# 실행 결과) 열별 평균: [201.21 225.78 820.54 302.26]
#           열별 최대: [6170. 265. 1156. 382.]   <- 사이클타임 최대 6170 이 수상함 (10번에서 다룸)
print()
print("[1-2] 덩어리가 되면 한 줄로 끝나는 일")
print("    열별 평균:", sensors.mean(axis=0))
print("    열별 최대:", sensors.max(axis=0))
# range(4) = 0,1,2,3. 센서 4개를 하나씩 돌며 출력
# "%-10s %9.2f" = 글자 서식. %-10s 는 왼쪽 정렬 10칸 글자, %9.2f 는 9칸에 소수 2자리
for i in range(4):
    print(
        "      %-10s 평균 %9.2f / 최대 %7.1f"
        % (names[i], sensors[:, i].mean(), sensors[:, i].max())
    )


# =================================================
# 2. 쌓는 방향 세 가지 - column_stack vstack hstack
# =================================================
# [이 섹션에서 배우는 것]
#   합치는 방향에 따라 표 모양이 완전히 달라짐. 센서를 "칸"으로 둘지 "줄"로 둘지가 갈림.
#   분석에선 보통 (시점, 센서) = column_stack 모양을 씀.
# 합치는 함수가 세 개 있습니다. 이름이 비슷해서 자주 헷갈립니다.
# 작은 배열로 먼저 눈에 익히고 센서로 갑니다.
# vstack = 위아래로 쌓기. 줄이 늘어납니다.
# hstack = 좌우로 이어 붙이기
# * 1차원 배열끼리 hstack 하면 2차원이 안 됩니다. 한줄로 길어져요.

print("=" * 60)
print("[2] 쌓는 방향이 세 가지")

a = np.array([1.0, 2.0, 3.0])
b = np.array([10.0, 20.0, 30.0])
# 실행 결과 요약)
#   column_stack -> (3, 2) : a, b 가 세로 칸 2개
#   vstack       -> (2, 3) : a, b 가 가로 줄 2개
#   hstack       -> (6,)   : [1 2 3 10 20 30] 한 줄로 이어짐
print("    a:", a, "/ b:", b)
print("    np.column_stack([a, b]) -> shape", np.column_stack([a, b]).shape)
print(np.column_stack([a, b]))
print("    np.vstack([a, b])       -> shape", np.vstack([a, b]).shape)
print(np.vstack([a, b]))
print("    np.hstack([a, b])       -> shape", np.hstack([a, b]).shape)
print(np.hstack([a, b]))

print()
print("[2-1] 그래서 센서 네 개를 vstack 하면")
stacked = np.vstack([ct, cyl, inj, clamp])
print("    vstack  shape:", stacked.shape, "<- 센서가 '줄' 이 됐습니다")
print("    column_stack shape:", sensors.shape, "<- 센서가 '칸' 입니다")
# (4, 50) 에서 axis=0 평균 -> 결과 50개 = "시점마다 서로 다른 센서 4개를 섞은 평균"
# 단위가 다른 값(초, 압력)을 섞은 평균이라 뜻이 없는 숫자. 방향을 잘못 쌓으면 이렇게 됨
print("    vstack 한 것의 열별 평균 개수:", stacked.mean(axis=0).shape)
print("    앞 3개 값:", stacked.mean(axis=0)[:3])
# .T = 전치(transpose). 행과 열을 맞바꿈. (4, 50) -> (50, 4)
#   예) [[1,2,3],[4,5,6]].T -> [[1,4],[2,5],[3,6]]
print("    옮겨 심기(.T) 로도 같아지나:", np.array_equal(stacked.T, sensors))


# ==========================================
# 3. 길이가 안 맞으면 터집니다.
# ==========================================
# [이 섹션에서 배우는 것]
#   column_stack·vstack 은 길이가 다르면 ValueError 로 멈춤 -> 오히려 고마운 경고.
#   hstack 은 오류 없이 붙어 버림 -> 실수를 못 알아채는 위험한 경우.
# 합치기는 "개수가 똑같을 때만" 됩니다. 센서 하나가 한 줄 덜 기록됐다고 해 봅시다.
# 현장에서 자주 있는 일입니다 - 어떤 센서가 마지막 사이클에 신호를 못 보냈거나,
# 파일을 자를 때 한 줄이 잘렸거나.

print("=" * 60)
print("[3] 길이가 안 맞으면")

short = cyl[:49]  # 실린더압력에서 마지막 한 개를 뺀 것
print("    ct 길이", ct.size, "/ short 길이", short.size)
# try / except = "일단 해 보고(try), 오류가 나면 멈추지 말고 except 쪽을 실행해"
#   as e -> 오류 내용을 e 에 담음. type(e).__name__ = 오류 이름('ValueError')
# 실행 결과) column_stack: ValueError - ... size 50 and ... size 49
try:
    np.column_stack([ct, short])
except ValueError as e:
    print("    column_stack:", type(e).__name__, "-", e)
try:
    np.vstack([ct, short])
except ValueError as e:
    print("    vstack      :", type(e).__name__, "-", e)
# 실행 결과) hstack : (99,)  <- 50 + 49 가 그냥 이어 붙음. 오류 없이 조용히 틀림
print("    hstack      :", np.hstack([ct, short]).shape, "<- 이건 오류가 안 납니다")


# =============================================================
# 4. 빈칸이 있는 파일 - loadtxt는 멈추고 genfromtxt 는 nan을 넣습니다.
# =============================================================
# [이 섹션에서 배우는 것]
#   현장 데이터는 거의 항상 어딘가 비어 있음 (센서 통신 끊김 등).
#   loadtxt 는 빈 칸에서 멈추고, genfromtxt 는 빈 칸을 nan 으로 채워 끝까지 읽어 줌.
# 02단원 7에서 "빈 칸이 있으면 이렇게 된다"를 말로만 했습니다.
# 오늘 그 파일이 있음. 유압쿨러에는 빈 칸이 6개 있습니다.

# 결측 = 값이 비어 있는 것. 센서가 신호를 못 보냈거나,
# 기록이 누락됐거나, 사람이 안 적었거나. 이유는 여러 가지입니다.
# 영어로는 미싱 벨류
#
# nan = Not a Number. "숫자가 아님" 이라는 뜻의 값입니다.
# nan -> 0이 아님, 빈 문자열도 아님, "여기 값이 없다"를 숫자 자리에 넣어 두는 표시.
# 소수 배열에만 들어갈 수 있습니다.
print("=" * 60)
print("[4] 빈 칸이 있는 파일을 읽으면")

# 실행 결과) loadtxt : ValueError - could not convert string '' to float64 at row 5, column 3.
#   빈 문자열 '' 을 숫자로 못 바꿔서 멈춘 것
try:
    np.loadtxt(COOL, delimiter=",", skiprows=1, encoding="utf-8-sig")
except ValueError as e:
    print("    loadtxt    :", type(e).__name__, "-", e)
# genfromtxt = loadtxt 의 형. 빈 칸을 만나면 멈추지 않고
#           그 자리에 nan 을 넣고 계속 읽습니다.
#           ★ 손잡이 이름이 다릅니다 - loadtxt 는 skiprows, genfromtxt 는 skip_header 입니다.
#             같은 일(첫 줄 건너뛰기)인데 이름이 달라요. 외우지 말고 틀리면 고치면 됩니다.
cool = np.genfromtxt(COOL, delimiter=",", skip_header=1, encoding="utf-8-sig")
print("    genfromtxt : shape", cool.shape, "/ 읽기 성공")
# cool[:, 0] = 0번 열 전체. 열 6개를 이름 붙여 하나씩 꺼내 둠
# status = 고장 여부 (0 정상, 1 고장)
cycle = cool[:, 0]
oil = cool[:, 1]
vib = cool[:, 2]
eff = cool[:, 3]
power = cool[:, 4]
status = cool[:, 5]
# 실행 결과) [0.52 0.522 0.562 0.524 0.509 nan 0.514 0.519]  <- 6번째가 빈 칸
print("    vibration 앞 8개:", vib[:8])
# np.isnan(배열) = 칸마다 "nan 이냐?" -> True/False 배열. .sum() 하면 True 개수
#   예) isnan([1, nan, 3]) -> [False, True, False] -> sum = 1
# 실행 결과) 총 6개 / 열별 [0 0 6 0 0 0]  <- 진동(2번 열)에만 결측이 몰려 있음
print("    nan 총 개수:", np.isnan(cool).sum())
print("    열별 nan 개수:", np.isnan(cool).sum(axis=0))


# =================================================
# 5. nan 함정 둘 - 평균이 nan 이 되고, == 로는 못 찻습니다.
# =================================================
# [이 섹션에서 배우는 것]
#   함정 1: nan 이 하나라도 섞이면 mean·max·sum·std 가 전부 nan. 오류도 안 남.
#   함정 2: nan 은 자기 자신과도 같지 않음 -> == 로 찾으면 0개. isnan 을 써야 함.
#   예) [10, 12, nan, 11] 의 평균 -> nan. "10, 12, 11 평균 11" 이 나오지 않음
# 결측이 6개 있다는 걸 알았습니다. 44개는 멀쩡한 값입니다.
# 그럼 평균을 내면 44개의 평균이 나올 것 같습니다. 그렇게 되는지 봅시다.
print("=" * 60)
print("[5] 함정 둘 - nan 이 섞인 배열")

# 실행 결과) 네 줄 모두 nan
print("    vib.mean() :", vib.mean())
print("    vib.max()  :", vib.max())
print("    vib.sum()  :", vib.sum())
print("    vib.std()  :", vib.std())
print("    오류는 안 났습니다. 프로그램이 멀쩡히 돌았어요.")

# 그럼 nan 을 찾아서 빼면 되겠습니다. 02단원 10번의 불리언 인덱싱을 써 봅니다.
# 실행 결과) (vib == np.nan).sum() : 0  /  nan == nan : False  /  nan != nan : True
#   "값이 없음" 끼리는 같은지 알 수 없다 -> 그래서 항상 False 로 약속해 둔 것
print()
print("[5-1] 그럼 nan 을 찾아 빼면 되겠네 - == 로 찾아보기")
print("    (vib == np.nan).sum() :", (vib == np.nan).sum())
print("    np.nan == np.nan      :", np.nan == np.nan)
print("    np.nan != np.nan      :", np.nan != np.nan)

# isnan = "이거 nan 이야?"를 값마다 물어보는 함수.
# 결과는 True/False 배열입니다.
print()
print("[5-2] np.isnan 으로 찾기")
print("    np.isnan(vib).sum()   :", np.isnan(vib).sum())
# cycle[True/False 배열] = True 자리의 cycle 값만 골라냄 (불리언 인덱싱)
# .astype(int) = 소수(6.0) -> 정수(6) 로 바꿔 보기 좋게
# 실행 결과) [ 6 13 20 27 34 41]  <- 7사이클마다 규칙적으로 빠짐
print("    빈 칸이 난 시점       :", cycle[np.isnan(vib)].astype(int))


# nan 은 < 비교도 >= 비교도 전부 False -> 어느 쪽에도 안 세짐
# 실행 결과) 40 + 4 = 44. 50 이 아님 -> 6개(nan)가 조용히 사라짐
print()
print("[5-3] 조건으로 고를 때도 nan 은 조용히 빠집니다")
print("    (vib <  0.6).sum() :", (vib < 0.6).sum())
print("    (vib >= 0.6).sum() :", (vib >= 0.6).sum())
print("    두 개를 더하면     :", (vib < 0.6).sum() + (vib >= 0.6).sum(), "/ 전체 50")


# ==================================================
# 6. nanmean 으로 피하기 - 다만 몇 개로 나눈 평균인지 보세요.
# =================================================
# [이 섹션에서 배우는 것]
#   nan 을 건너뛰는 함수(nanmean 등)로 함정 1을 피함.
#   단, nanmean 은 "50개"가 아니라 "성한 44개"로 나눈 평균이라는 점을 확인함.
#   예) [10, nan, 20] -> nanmean = (10+20)/2 = 15  (3으로 나누지 않음)
# nan을 건너뛰고 재 주는 짝 함수들이 있습니다. 이름 앞에 nan을 붙이면 됩니다.
#
# nanmean = nan을 빼고 낸 평균
# nanstd = nan을 빼고 낸 표준편차
# nansum = nan을 빼고 낸 합. -> nan을 0처럼 취급합니다.

print("=" * 60)
print("[6] nan 을 건너뛰고 재는 함수들")

# 실행 결과) mean nan / nanmean 0.5660 / nanstd 0.1173 / nansum 24.904 / min·max 0.50 / 0.96
print("    vib.mean()        :", vib.mean())
print("    np.nanmean(vib)   : %.4f" % np.nanmean(vib))
print("    np.nanstd(vib)    : %.4f" % np.nanstd(vib))
print("    np.nansum(vib)    : %.3f" % np.nansum(vib))
print("    np.nanmin/nanmax  : %.2f / %.2f" % (np.nanmin(vib), np.nanmax(vib)))

# nanmean 이 "몇 개로 나눈 평균" 인지 직접 확인합니다.
print()
print("[6-1] 몇 개로 나눈 평균인가")
alive = (~np.isnan(vib)).sum()  # ~ 는 "뒤집기". nan 이 아닌 것의 개수
#   예) ~[True, False] -> [False, True]


# 실행 결과) 성한 44개 / 24.904 / 44 = 0.5660 (nanmean 과 같음) / 24.904 / 50 = 0.4981 (다름)
print("    성한 값의 개수      :", alive, "/ 전체", vib.size)
print("    nansum / 성한 개수  : %.4f" % (np.nansum(vib) / alive))
print("    nansum / 전체 50    : %.4f" % (np.nansum(vib) / 50))
print("    위 둘 중 nanmean 과 같은 것은 첫 번째입니다")

# 실행 결과) mean      -> [25.5 37.7  nan  44.7038 57.6998 0.08]  <- 진동 열만 nan
#           nanmean   -> [25.5 37.7 0.566 44.7038 57.6998 0.08]
#   status 평균 0.08 = 50개 중 4개(8%)가 고장(1)이라는 뜻
print()
print("[6-2] 열 전체를 한 번에 - axis 는 02단원 그대로")
print("    cool.mean(axis=0)      :", cool.mean(axis=0))
print("    np.nanmean(cool, axis=0):", np.nanmean(cool, axis=0))

# =====================================================================
# 실습 ① - 진동과 냉각효율을 묶고 결측을 세기
# =====================================================================
# [문제]
#   0번~6번에서 배운 것만 씁니다. 이상 탐지는 아직 안 합니다.
#     ① 유압쿨러의 vibration(2번 열)과 cooling_efficiency(3번 열)를
#        column_stack 으로 묶어 shape 와 ndim 을 찍으세요.
#     ② 묶은 배열의 ★열별 결측 개수를 세세요.
#     ③ 결측이 난 시점(cycle 값)을 찍으세요.
#     ④ 그냥 mean(axis=0) 과 np.nanmean(axis=0) 을 나란히 찍어 비교하세요.
#        표준편차도 np.nanstd 로 같이 찍으세요.
#     ⑤ 진동의 결측을 그 열의 nanmean 으로 채우고, 채운 뒤 평균과 표준편차가
#        채우기 전과 어떻게 다른지 보세요.

# [예상 결과]
#   ① shape (50, 2) / ndim 2
#   ② [6 0]          <- 진동에만 6개
#   ③ [ 6 13 20 27 34 41]
#   ④ 그냥 mean -> [ nan 44.7]  ·  nanmean -> 0.5660 / 44.7038
#   ⑤ 채운 뒤 평균 0.5660(같음) / 표준편차 0.1101(줄었음)

print("=" * 60)
print("[실습 1] 진동과 냉각효율을 한 덩어리로 묶고 결측을 세기")
pair = np.column_stack([vib, eff])  # 1 묶기
print(pair, "뭐니")
print(pair.shape, pair.ndim)

# 실습 2
print("열별 결측 개수:", np.isnan(pair).sum(axis=0))

# 실습3
# pair[:, 0] = 묶은 표의 0번 열(진동). 거기서 nan 인 자리의 cycle 만 골라냄
print("결측이 난 시점", cycle[np.isnan(pair[:, 0])].astype(int))

# 실습4
print("그냥 mean", pair.mean(axis=0))
print("nanmean", np.nanmean(pair, axis=0))
print("nanstd", np.nanstd(pair, axis=0))

# 실습5
# np.where(조건, A, B) = 조건이 True 인 칸은 A, False 인 칸은 B 로 채운 새 배열
#   예) where([T, F, T], 0, [5, 6, 7]) -> [0, 6, 0]
#   여기선 "nan 자리는 평균(0.566)으로, 나머지는 원래 값 그대로"
# 표준편차가 줄어드는 이유: 평균과 똑같은 값 6개가 추가돼 "평균에서 떨어진 정도"가 희석됨
#   -> 평균 채우기는 데이터를 실제보다 얌전해 보이게 만듦. 알고 쓰기
filled = np.where(np.isnan(vib), np.nanmean(vib), vib)
print(filled.mean(), filled.std())
print(np.nanmean(vib), np.nanstd(vib))


# ===========================================================
# 7. 센서마다 자가 다릅니다 - 그대로 비교하면 진동은 영원히 안 걸립니다.
# ===========================================================
# [이 섹션에서 배우는 것]
#   센서마다 숫자 크기(단위)가 다름. 오일 온도는 35~58, 진동은 0.5~0.96.
#   "평균에서 2 이상 벗어나면 이상" 같은 고정 숫자 규칙은
#   큰 센서는 너무 많이 잡고, 작은 센서(진동)는 고장이 나도 절대 못 잡음.
#   예) 진동 0.5 -> 0.96 은 거의 2배로 뛴 큰 변화인데, 차이는 0.46 밖에 안 됨
# 유압쿨러에는 센서가 네 개 있습니다. 각각 어떤 범위의 값을 갖는지 먼저 봅니다.
# 재기 전에 크기부터 봅니다.
print("=" * 60)
print("[7] 센서마다 자가 다릅니다")

cols = [oil, vib, eff, power]
labels = ["oil_temperature", "vibration", "cooling_efficiency", "cooling_power"]
# 실행 결과)
#   oil_temperature     35.30 ~ 57.90  평균 37.700
#   vibration            0.50 ~  0.96  평균  0.566
#   cooling_efficiency  19.00 ~ 47.77  평균 44.704
#   cooling_power       54.40 ~ 61.73  평균 57.700
print("    센서별 범위와 평균")
for i in range(4):
    print(
        "      %-19s %7.2f ~ %7.2f   평균 %7.3f"
        % (labels[i], np.nanmin(cols[i]), np.nanmax(cols[i]), np.nanmean(cols[i]))
    )

print()
print("[7-1] '평균에서 2 이상 떨어지면 이상' 이라는 규칙을 그대로 적용하면")
# np.abs = 절댓값. 위로 2 벗어나든 아래로 2 벗어나든 똑같이 "2 떨어짐"으로 봄
#   예) abs([-3, 1, 5]) -> [3, 1, 5]
# 실행 결과) oil 21개 / vibration 0개 / efficiency 36개 / power 11개
#   -> 진동은 0개. 고장 구간도 못 잡음
for i in range(4):
    far = (np.abs(cols[i] - np.nanmean(cols[i])) > 2).sum()
    print("      %-19s 2 이상 떨어진 값 %2d 개" % (labels[i], far))

print()
print("[7-2] 그런데 실제로 고장난 시점은")
# status == 1 -> 고장 시점만 True. 그걸로 cycle 과 vib 를 골라냄
# 실행 결과) 고장 시점 [47 48 49 50] / 그때 진동 [0.91 0.93 0.94 0.96] / 평소의 1.77 배
print("    status 가 1 인 시점:", cycle[status == 1].astype(int))
print("    그때 진동        :", vib[status == 1])
print("    평소 진동(앞 5개):", vib[:5])
print(
    "    평소의 몇 배인가 : %.2f 배" % (vib[status == 1].mean() / np.nanmean(vib[:45]))
)


# ===================================
# 8. 자를 통일하는 두 방법 - 정규화와 표준화
# ===================================
# [이 섹션에서 배우는 것]
#   단위가 다른 센서를 같은 "자"로 맞추는 두 방법.
#   정규화(min-max): 최솟값 0, 최댓값 1. 예) [10, 15, 20] -> [0, 0.5, 1]
#   표준화(z-score): 평균 0, 표준편차 1. "평균에서 얼마나 튀었나"를 센서 상관없이 비교 가능
#   공장 비유: 모터 온도 평소 60도 ± 2도인데 66도 -> 표준편차 3개만큼 튐 -> z = 3
# 정규화 = 값을 0과 1 사이로 옮기는 것.
# 표준화 = 평균을 0, 표준편차를 1이 되게 옮기는 것.
# 표준편차 = 값들이 평균에서 평균적으로 얼마나 떨어져 있나를 하나의 숫자로 나타낸 것.
# 크면 흩어져 있고, 작으면 모여 있습니다.
#   예) [59, 60, 61] -> 평균 60, 표준편차 약 0.8 (모여 있음)
#       [40, 60, 80] -> 평균 60, 표준편차 약 16.3 (흩어져 있음)
print("=" * 60)
print("[8] 자를 통일하는 두 가지 방법")

print("[8-1] 정규화 - 가장 작은 값을 0, 가장 큰 값을 1 로")
scaled = (oil - oil.min()) / (oil.max() - oil.min())
# ★ 이 한 줄에 네 가지가 겹쳐 있습니다. ★안쪽부터 떼어 보세요 -
#   oil.min()                50개 중 가장 낮은 온도
#   oil.max() - oil.min()    가장 높은 온도와 가장 낮은 온도의 ★차이(자의 전체 길이)
#   oil - oil.min()          모든 값에서 최솟값을 뺍니다 -> 가장 낮은 값이 0 이 됩니다
#   (위) / (아래)             그걸 자의 전체 길이로 나눕니다 -> 가장 높은 값이 1 이 됩니다
#   ★ 가운데 두 줄이 02단원의 브로드캐스팅입니다. 값 하나(최솟값)를 50개 전부에서
#   (보충) 숫자 예) oil 이 [35, 40, 55] 이면 -> min 35, 길이 20 -> [0/20, 5/20, 20/20] = [0, 0.25, 1]
# 실행 결과) 앞 5개 [0. 0.0044 0.0044 0.0044 0.] / 뒤 4개 [0.9956 0.9956 0.9956 1.]
#   0.05 아래로 뭉친 개수: 45 / 앞 45개
#   -> 평소 값 45개가 전부 0 근처에 눌려 버림. 고장 4개가 최댓값을 차지해서 자가 늘어난 탓
print("    oil 원본 앞 5개  :", oil[:5])
print("    정규화 앞 5개    :", scaled[:5])
print("    소수점 4자리로   : %.4f %.4f %.4f %.4f %.4f" % tuple(scaled[:5]))
print("    정규화 뒤 4개    :", scaled[-4:])
print("    최솟값 / 최댓값  :", scaled.min(), "/", scaled.max())
print("    0.05 아래로 뭉친 개수:", (scaled[:45] < 0.05).sum(), "/ 앞 45개")
print()
# 정규화의 약점: 기존 최댓값보다 큰 새 값이 오면 1 을 넘어 버림
# 실행 결과) 62.0 -> 1.1814 (1 초과) / np.clip 후 1.0000
print("[8-1-1] 새 측정값이 들어오면 - 정규화의 약점")
newval = 62.0
print("    새로 들어온 oil 값: %.1f (지금까지의 최대는 %.1f)" % (newval, oil.max()))
print(
    "    같은 자로 정규화  : %.4f  <- 1 을 넘었습니다"
    % ((newval - oil.min()) / (oil.max() - oil.min()))
)
# np.clip(값, 아래, 위) = 범위를 벗어난 값을 경계에 붙여 버림
#   예) clip([-1, 0.5, 1.3], 0, 1) -> [0, 0.5, 1]
#   단, 1.18 이었다는 "얼마나 넘었나" 정보는 사라짐
print(
    "    np.clip 으로 묶으면: %.4f"
    % np.clip((newval - oil.min()) / (oil.max() - oil.min()), 0, 1)
)

print()
print("[8-2] 표준화 - 평균을 0, 표준편차를 1 로")
# (값 - 평균) / 표준편차. oil 은 결측이 없어서 그냥 mean·std 써도 됨
zoil = (oil - oil.mean()) / oil.std()
# 실행 결과) 평균 37.7000 / 표준편차 5.9599
#   앞 5개 약 -0.40 (평소 값, 평균보다 살짝 아래)
#   뒤 4개 약 3.37~3.39 (고장 구간, 평균보다 표준편차 3개 넘게 위)
#   표준화한 것의 평균 / 표준편차: -0.0000000000 / 1.0000000000
#   ( -0.0000 은 컴퓨터 소수 계산의 아주 작은 오차. 사실상 0 )
print("    oil 평균 %.4f / 표준편차 %.4f" % (oil.mean(), oil.std()))
print("    표준화 앞 5개    :", zoil[:5])
print("    표준화 뒤 4개    :", zoil[-4:])
print("    표준화한 것의 평균 / 표준편차: %.10f / %.10f" % (zoil.mean(), zoil.std()))

print()
print("[8-3] 네 센서를 전부 표준화해서 같이 놓으면")
# 진동은 nan 이 있어서 nanmean·nanstd 로 표준화
zvib = (vib - np.nanmean(vib)) / np.nanstd(vib)
zeff = (eff - eff.mean()) / eff.std()
zpow = (power - power.mean()) / power.std()
# 실행 결과) 시점 47~50
#   oil : 약  3.37 ~  3.39  (위로 튐)
#   vib : 약  2.93 ~  3.36  (위로 튐)
#   eff : 약 -3.37 ~ -3.40  (아래로 튐 = 냉각효율이 뚝 떨어짐)
#   pow : 약 -0.47 ~  1.17  (평소 범위. 냉각전력은 고장 신호가 아님)
#   -> 같은 자로 놓으니 "어느 센서가 얼마나 튀었나"를 바로 비교 가능
print("    시점 47~50 의 표준화 값")
print("      oil :", zoil[-4:])
print("      vib :", zvib[-4:])
print("      eff :", zeff[-4:])
print("      pow :", zpow[-4:])
print("    7-1 에서 0 개였던 진동이 여기서는 3 을 넘습니다")


# ====================================
# Z-score로 이상 고르기 - 3시그마 규칙
# ====================================
# [이 섹션에서 배우는 것]
#   표준화 값에 "3" 이라는 기준선을 그어 이상을 자동으로 골라냄.
#   공장 비유: 모터 온도 평균 60도, 표준편차 2도 -> 66도 넘거나 54도 밑이면 알람 (60 ± 3x2)
# 8번에서 만든 표준화 값(Z-score)에 기준선 하나를 그으면 이상 탐지가 됩니다.
# Z-score = (값 - 평균) / 표준편차.
# "이 값이 평균에서 표준편차 몇 개만큼 떨어져 있나"를 나타내는 숫자입니다.
# z가 2면 "평균 표준편차 2개만큼 위" 라는 뜻.
#
# 시그마 = 표준편차를 가리키는 그리스 글자의 이름
# "3시그마" = "표준편차 3개만큼" 이라는 뜻이고, Z가 3이라는 말과 같습니다.
# 현장에서는 쓰리 시그마 라고 영어로 말하는 사람이 더 많습니다.
#
# 3시그마 규칙 =  "|Z| 가 3을 넘으면 이상으로 본다"는 널리 쓰는 관습입니다.
# 왜 3인가? = 값이 좌우 대칭인 산 모양으로 흩어져 있을 때 |Z| > 3 인 값은
# 전체의 0.3% 정도밖에 안나옵니다. 그래서 "천 개 중 셋 꼴로 드물다"를
# 기준으로 삼은 것.

# -중요- 3은 약속입니다. 자연법칙이 아니예요. 2로 하는 현장도 4로 하는 현장도 있습니다.
# "좌우 대칭인 산 모양"
#   (보충) = 정규분포. 평균 근처에 값이 제일 많고, 멀어질수록 양쪽으로 똑같이 줄어드는 모양
print("=" * 60)
print("[9] Z-score 로 이상을 고르기")


zabs = np.abs(zoil)  # 절댓값. 위로 튄 것과 아래로 튄 것을 같이 보려고
# 실행 결과) |Z| 최대 3.3893 / 시점 50
#   3시그마 밖 4개 [47 48 49 50] / 2시그마 밖도 4개 [47 48 49 50]
#   -> 고장 시점(status==1)과 정확히 일치
print("    oil 의 |Z| 앞 5개:", zabs[:5])
print("    |Z| 가 가장 큰 값: %.4f / 그 시점 %d" % (zabs.max(), cycle[zabs.argmax()]))
print("    3 시그마 밖 개수 :", (zabs > 3).sum(), "/ 시점", cycle[zabs > 3].astype(int))
print("    2 시그마 밖 개수 :", (zabs > 2).sum(), "/ 시점", cycle[zabs > 2].astype(int))

# argmax = "가장 큰 값이 몇 번째에 있나"를 알려주는 함수.
# max는 값을 주고 argmax는 자리를 줍니다. 짝으로 외우세요.
# argmin은 가장 작은 값의 자리
#   예) [10, 50, 30] -> max 50, argmax 1 (0번부터 셈)


print()
print("[9-1] 같은 일을 진동으로 (nan 이 섞인 열)")
# 실행 결과) 3시그마 밖 3개 [48 49 50] / 2시그마 밖 4개 [47 48 49 50]
#   -> 진동은 47번(z 2.93)이 3 에 살짝 못 미침. 기준선 3 은 "약속"이라는 게 여기서 보임
zvabs = np.abs(zvib)
print(
    "    3 시그마 밖 개수 :", (zvabs > 3).sum(), "/ 시점", cycle[zvabs > 3].astype(int)
)
print(
    "    2 시그마 밖 개수 :", (zvabs > 2).sum(), "/ 시점", cycle[zvabs > 2].astype(int)
)
print("    nan 자리의 |Z|   :", zvabs[np.isnan(vib)][:3])
# 왜 nan 자리의 |Z|가 nan 인가 - Z-score는 (값 - 평균) / 표준편차
# 값이 nan 이니 뺄셈도 나눗셈도 nan이 됩니다
# 그리고 nan은 어떤 비교에도 False를 줍니다. 그래서 >  3 세면 조용히 빠짐.

print("    nan 은 > 3 비교에서 False 가 되어 조용히 빠집니다")


# =========================================
# 10. 이상치가 자기를 숨기는 장면
# =========================================
# [이 섹션에서 배우는 것]
#   아주 큰 이상치는 평균과 표준편차 자체를 끌어올려서, 다른 이상치를 "정상"처럼 보이게 만듦.
#   예) [20, 21, 20, 90, 6000] -> 평균 약 1230, 표준편차 약 2385
#       90 은 평소(20)의 4배가 넘는데, 이 자로 재면 평균보다 오히려 아래 -> 안 걸림
#   해결: 잡힌 이상치를 빼고 평균·표준편차를 다시 재는 걸 결과가 안 바뀔 때까지 반복.
# 9번은 운이 좋았습니다. 이번에는 다이캐스팅 사이클타임으로 같은 일을 해 봅니다.
# 숫자를 먼저 눈으로보고, 분석 전에 눈으로 보는 건 언제나 남는 장사입니다.

print("=" * 60)
print("[10] 이상치가 자기를 숨기는 장면")

# 실행 결과)
#   1~10 번 : 20.7 ~ 20.9 근처 (평소 사이클타임 약 21초)
#   41~50번 : [36. 36.2 652.3 21.3 21.6 91.2 38.1 1885.3 36.1 6170.]
print("    사이클타임 50개를 눈으로 보기")
print("      1~10 번 :", ct[:10])
print("      41~50번 :", ct[40:])
print("    눈으로 수상한 것: 시점 43 · 46 · 48 · 50")

print()
print("[10-1] 1차 - 50개 전부로 평균과 표준편차를 재서 3시그마")
# 한 줄에 변수 두 개 동시에 담기. mean0 = 평균, sd0 = 표준편차
mean0, sd0 = ct.mean(), ct.std()
z0 = np.abs(ct - mean0) / sd0
# np.median = 중앙값. 줄 세웠을 때 한가운데 값. 튀는 값에 거의 안 흔들림
#   예) [20, 21, 22, 6000] -> 평균 1515.75, 중앙값 21.5
# 실행 결과) 평균 201.21 / 표준편차 895.21 / 중앙값 22.60
#   3시그마 밖 1개 [50] / 2시그마 밖도 1개 [50]
#   -> 6170 하나가 평균을 201, 표준편차를 895 로 부풀려서 43·46·48 이 숨어 버림
print("    평균 %.2f / 표준편차 %.2f" % (mean0, sd0))
print("    중앙값 %.2f  <- 평균과 이만큼 다릅니다" % np.median(ct))
print("    3시그마 밖:", (z0 > 3).sum(), "개 / 시점", tick[z0 > 3].astype(int))
print("    2시그마 밖:", (z0 > 2).sum(), "개 / 시점", tick[z0 > 2].astype(int))
print("    임계값을 2 로 낮춰도 개수가 그대로입니다")

print()
print("[10-2] 2차 - 1차에서 잡힌 것을 빼고 다시 재기")
# keep = 1차에서 정상(|Z| 3 이하)으로 본 자리만 True
# ct[keep] = 정상인 것만으로 평균·표준편차를 다시 잼
keep = z0 <= 3
mean1, sd1 = ct[keep].mean(), ct[keep].std()
z1 = np.abs(ct - mean1) / sd1
# 실행 결과) 남은 49개 / 평균 79.40 / 표준편차 275.40 -> 3시그마 밖 2개 [48 50]
#   하나 빼니까 숨어 있던 48번(1885.3)이 드러남
print("    남은 개수 %d / 평균 %.2f / 표준편차 %.2f" % (keep.sum(), mean1, sd1))
print("    3시그마 밖:", (z1 > 3).sum(), "개 / 시점", tick[z1 > 3].astype(int))

print()
print("[10-3] 멈출 때까지 반복")
# np.ones(개수, dtype=bool) = 전부 True 인 배열. 처음엔 50개 모두 "정상 후보"로 시작
mask = np.ones(ct.size, dtype=bool)


# for turn in range(1, 6) = 최대 5번 반복 (turn 은 1,2,3,4,5)
# break = 반복을 즉시 끝냄
# 흐름: 정상 후보(mask)로 평균·표준편차 재기 -> 3시그마 밖 찾기
#       -> 그 결과가 지난번과 같으면 멈춤, 다르면 정상 후보를 새로 정하고 다시
# 실행 결과)
#   1차: 50개 / 평균 201.21 / 표준편차 895.21 -> [50]
#   2차: 49개 / 평균  79.40 / 표준편차 275.40 -> [48 50]
#   3차: 48개 / 평균  41.77 / 표준편차  89.80 -> [43 48 50]
#   4차: 47개 / 평균  28.79 / 표준편차  11.67 -> [43 46 48 50]
#   5차: 46개 / 평균  27.43 / 표준편차   7.25 -> [43 46 48 50]  -> 안 바뀜, 멈춤
#   -> 큰 것부터 하나씩 벗겨지며 숨어 있던 이상치가 차례로 드러남
for turn in range(1, 6):
    m, s = ct[mask].mean(), ct[mask].std()
    far = np.abs(ct - m) / s > 3
    print(
        "    %d차: 성한 값 %2d개 / 평균 %8.2f / 표준편차 %8.2f -> 3시그마 밖 %d개 %s"
        % (turn, mask.sum(), m, s, far.sum(), tick[far].astype(int))
    )
    # ~far = 이상이 아닌 자리. 그게 지금 mask 와 똑같으면 더 바뀔 게 없음
    if np.array_equal(~far, mask):
        print("    %d차에서 결과가 안 바뀝니다. 여기서 멈춥니다." % turn)
        break
    mask = ~far


# ===========================================
# 11. 임계값을 바꿔 보기 사분위수라는 다른 자로 검산
# ===========================================
# [이 섹션에서 배우는 것]
#   1) 자(평균·표준편차)가 오염돼 있으면 기준선을 아무리 내려도 못 잡음.
#      자가 깨끗하면 기준선 1.5~3 어디서나 같은 답이 나옴.
#   2) IQR(사분위 범위) = 평균을 안 쓰는 자. 튀는 값에 안 흔들려서 한 번에 답이 나옴.
# 10번에서 "임계값을 2 로 낮춰도 그대로"를 봤습니다. 끝까지 내려 봅니다.

print("=" * 60)
print("[11] 임계값을 바꿔 보기 · 그리고 다른 자로 검산")

# for t in (1.0, 1.5, ...) = 괄호 안 값을 하나씩 t 에 넣어 반복
# 실행 결과) 1차 자(오염된 자)로는 1.0 까지 내려도 [48 50] 2개가 최대
print("    1차 평균·표준편차로 임계값만 바꾸면")
for t in (1.0, 1.5, 2.0, 2.5, 3.0):
    print(
        "      |Z| > %.1f  ->  %2d 개  %s"
        % (t, (z0 > t).sum(), tick[z0 > t].astype(int))
    )

print()
# 실행 결과) 깨끗한 자로는 1.5~3.0 모두 [43 46 48 50] 4개로 같음
#   1.0 은 19개 -> 너무 낮은 기준선은 정상도 마구 잡아 버림 (오탐)
print("    마지막 차수 평균·표준편차로 같은 임계값을 쓰면")
mf, sf = ct[mask].mean(), ct[mask].std()
zf = np.abs(ct - mf) / sf
for t in (1.0, 1.5, 2.0, 2.5, 3.0):
    print(
        "      |Z| > %.1f  ->  %2d 개  %s"
        % (t, (zf > t).sum(), tick[zf > t].astype(int))
    )


print()
print("[11-1] 사분위수로 한 번에 - 평균을 안 쓰는 자")
# np.percentile(배열, [25, 75]) = 줄 세웠을 때 아래에서 25% 지점, 75% 지점의 값
#   q1 = 1사분위(하위 25%), q3 = 3사분위(상위 25% 시작점)
#   예) 1~100 을 줄 세우면 q1 약 25, q3 약 75
# IQR = q3 - q1 = 가운데 50% 값들이 퍼진 폭. 양 끝의 튀는 값은 아예 계산에 안 들어감
# 경계 = q1 - 1.5*IQR 아래, q3 + 1.5*IQR 위 -> 바깥이면 이상치 (1.5 도 관습적인 약속)
#   공장 비유: 사이클타임 가운데 절반이 21~36초 -> 폭 15초 -> 58.65초 넘으면 이상
q1, q3 = np.percentile(ct, [25, 75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr

# 실행 결과) q1 20.90 / q3 36.00 / IQR 15.10 / 경계 -1.75 아래 또는 58.65 위
#   바깥 4개 [43 46 48 50] -> 반복 없이 한 번에 10-3 과 같은 답 (True)
print("    1사분위 %.2f / 3사분위 %.2f / IQR %.2f" % (q1, q3, iqr))
print("    바깥 경계: %.2f 아래 또는 %.2f 위" % (low, high))
# | = "또는"(OR). 둘 중 하나라도 True 면 True. (and 대신 &, or 대신 | 를 배열에선 씀)
far_iqr = (ct < low) | (ct > high)
print("    바깥 개수:", far_iqr.sum(), "개 / 시점", tick[far_iqr].astype(int))
print(
    "    10-3 의 마지막 차수와 같은 답인가:",
    np.array_equal(tick[far_iqr], tick[zf > 3]),
)
