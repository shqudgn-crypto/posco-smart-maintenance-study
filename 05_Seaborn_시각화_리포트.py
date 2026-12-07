# =============================================
# 05 단원. Seaborn 기초 - 분포·범주·관계 그리고 시각화 리포트 (교재 18단원)
# =============================================
# 레포 가이드 번호 10 = 교재 18단원 (강의 18_01, 18_02 두 PDF)
#   18_01  분포와 범주 시각화  - histplot · boxplot · countplot · barplot
#   18_02  관계분석과 리포트   - scatterplot · corr · heatmap · subplots · savefig
#
# 교재는 equipment_sensor.csv(온도·압력·진동·전류·습도·설비라인·판정)를 씁니다.
# 그 파일은 우리 data 폴더에 없어서 18_열처리.csv 로 같은 일을 합니다.
#   교재          ->  이 파일
#   설비라인(A·B·C) ->  라인(주간·야간·특근)
#   판정(양품·불량) ->  판정(정상·이상)
#   온도          ->  소입로온도
#   꼬리 긴 센서(진동) -> 제어출력 (왼쪽 꼬리)
# 그래서 교재의 숫자(온도 74.8, 진동 이상치 6개 등)와 여기 숫자는 다릅니다.
#
# 그림 창: plt.show() 에서 창이 뜨고 멈춥니다. 창을 닫아야 다음 줄로 갑니다.
# (선생님 메모) 창 없이 결과 숫자만 보고 싶으면 터미널에서 MPLBACKEND=Agg 를 켜고 실행.
#   그러면 그림 창이 안 뜨고 print 결과만 쭉 나옴. 그림 확인은 창 모드에서.

# import = 남이 만들어 둔 도구 상자를 꺼내 오기. as 뒤는 짧은 별명.
#   pandas(pd) 표 다루기 / numpy(np) 숫자 계산 / matplotlib.pyplot(plt) 그림 바탕 / seaborn(sns) 통계 그림
import os
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib import font_manager


def dp(name):
    """
    실행 위치가 어디든 data 폴더를 찾아주는 작은 도우미 함수

    "data/18_열처리.csv" 지금 있는 폴더 아래의 data를 뜻함.
    그래서 터미널이 어느 폴더에 서있느냐에 따라 같은 코드가 되기도 하고
    FileNotFoundError가 되기도 한다.
    """
    # __file__ = 지금 실행 중인 이 .py 파일의 경로. dirname 은 그 파일이 든 폴더만 떼어 냄.
    # os.path.join("data", name) = 폴더와 파일 이름을 OS 에 맞는 구분자(\ 또는 /)로 이어 붙임.
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


HEAT = dp("18_열처리.csv")  # 297행 7열. 오늘 쓰는 유일한 파일
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "05_Seaborn_시각화_리포트"
)
OUT_SHOW = "outputs/05_Seaborn_시각화_리포트"  # 화면에 찍을 짧은 이름
# exist_ok=True = 폴더가 이미 있어도 오류 내지 말고 넘어가라는 뜻. 두 번 실행해도 안전.
os.makedirs(OUT, exist_ok=True)

# 창 없이(MPLBACKEND=Agg) 검사로 돌릴 때 show 마다 뜨는 안내를 끕니다. 창이 뜨는 PC 에선 상관없음.
# filterwarnings("ignore", message=...) = 이 문장으로 시작하는 경고는 화면에 찍지 말라는 뜻.
warnings.filterwarnings("ignore", message="FigureCanvasAgg is non-interactive")


# ==================================
# 0. 왜 그림으로 보나 - 평균만 보면 놓치는 것
# ==================================
# [배우는 것] 평균 하나로 요약하면 무엇이 사라지는지.
# [왜] 설비 이상은 '평균에서 조금 벗어남' 이 아니라 '양 끝으로 튐' 인 경우가 많음. 그림이 그걸 잡아 줌.
# 상황) 판정이 '이상' 인 줄은 온도가 어땠을까요? 평균부터 재 봅니다.
# read_csv = CSV 파일을 표(DataFrame)로 읽음.
#   encoding="utf-8-sig" = 엑셀이 저장한 한글 CSV 맨 앞의 보이지 않는 표식(BOM)을 떼고 읽음.
#   이걸 빼면 첫 열 이름이 '\ufeff라인' 처럼 깨져서 df["라인"] 이 KeyError 가 날 수 있음.
df = pd.read_csv(HEAT, encoding="utf-8-sig")

print("=" * 60)
print("[0] 판정별 소입로온도 평균")
# groupby("판정")["소입로온도"].mean() = 판정(정상/이상)별로 묶어서 온도 평균.
#   엑셀 피벗테이블과 같은 일. 실행하면 {'이상': 856.88, '정상': 859.53} 이 나옴.
print(df.groupby("판정")["소입로온도"].mean().round(2).to_dict())
# 평균만 보면 "이상은 2.7도쯤 낮다" 로 끝납니다.

print("[0-1] 이상 12줄의 온도를 하나씩 보면")
# df[df["판정"] == "이상"] = 조건이 True 인 줄만 골라 냄 (불리언 인덱싱).
# sorted(...) = 작은 값부터 줄 세우기. tolist() 는 리스트로 바꿔 print 가 깔끔하게.
print(sorted(df[df["판정"] == "이상"]["소입로온도"].tolist()))
# 9개는 851~855 로 낮고, 3개는 866~869 로 높습니다. 양쪽 끝에 갈라져 있어요.
# 평균은 이 둘을 섞어서 "조금 낮다" 로 뭉개 버렸습니다.
# 297개를 다 찍어 볼 수는 없습니다. 그래서 그림을 그립니다.
#
# 사람의 뇌는 숫자 비교엔 약하고 모양·색 차이엔 강합니다.
# 1초마다 재면 하루 8만 6천 개가 넘습니다. 표로는 못 봅니다.
# 시각화 = 꾸미는 일이 아니라 신호를 빨리 찾는 분석 도구.


# ==================================
# 1. Seaborn 시작 - sns 는 본체, plt 는 마무리
# ==================================
# [배우는 것] Seaborn 그래프의 기본 3단계 틀.
# [왜] 이 틀 하나만 익히면 histplot·boxplot·heatmap 이 이름만 바뀌고 똑같이 그려짐.
# Matplotlib(04 단원) = 강력하지만 색·축·범례를 한 줄씩 손으로 정해야 합니다.
# Seaborn = 그 위에 얹은 도구. 장점 셋 - ① 코드가 짧다 ② Pandas 표를 그대로 받는다
#   ③ 분포·박스플롯·heatmap 같은 통계 그래프가 기본 탑재
# 모든 그래프가 같은 3단계입니다. 오늘 이 모양만 계속 반복됩니다.
#   STEP 1  sns.무슨plot(data=df, x=...)   본체 그리기
#   STEP 2  plt.title / xlabel / ylabel    제목·축 이름 (단위까지)
#   STEP 3  plt.show()                     화면에 띄우기
# Seaborn 을 쓴다고 Matplotlib 을 안 쓰는 게 아닙니다. 둘은 한 팀입니다.
#
# 별명 pd · plt · sns 는 전 세계 공통 약속입니다. 임의로 바꾸지 않습니다.
# sns.set_theme(style="whitegrid") = 배경 테마. 작업 맨 처음 한 번만 부릅니다.
#   context="talk" 를 더하면 발표용으로 글자가 커집니다.


def set_korean():
    """내 컴퓨터에 있는 한글 글꼴 후보 중 첫 번째를 씁니다 (윈도우·맥 둘 다)"""
    # fontManager.ttflist = 이 컴퓨터에 깔린 글꼴 목록. {f.name for f in ...} 는 이름만 모은 집합.
    # 후보를 앞에서부터 확인하다가 있으면 그 글꼴로 정하고 break 로 반복을 멈춤.
    for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
        if font_name in {f.name for f in font_manager.fontManager.ttflist}:
            # plt.rcParams = matplotlib 의 '기본 설정판'. 여기 값을 바꾸면 이후 모든 그림에 적용됨.
            plt.rcParams["font.family"] = font_name
            break
    plt.rcParams["axes.unicode_minus"] = False  # 음수 빼기 기호가 네모로 깨지는 것 방지


print("=" * 60)
print("[1] set_theme 을 부르면 글꼴이 어떻게 되나")
set_korean()
print("    글꼴 먼저 설정:", plt.rcParams["font.family"])
# set_theme(style="whitegrid") = 흰 배경 + 옅은 격자. 다른 스타일: darkgrid, white, ticks.
# 실행하면 바로 아래 print 처럼 글꼴이 'sans-serif' 로 돌아가 버림 (다음 섹션 함정).
sns.set_theme(style="whitegrid")
print("    set_theme 뒤  :", plt.rcParams["font.family"], "<- 한글이 네모(□)로 나옵니다")


# ==================================
# 2. 한글 폰트 - 네모가 나오는 이유
# ==================================
# [배우는 것] 그래프 안 한글이 □□□ 로 깨지는 원인과 해결 순서.
# [왜] 제목·축 이름이 깨지면 리포트로 못 씀. 오류가 안 나서 그림을 봐야만 알게 됨.
# 컴퓨터가 고장 난 게 아닙니다. 기본 글꼴에는 영어·숫자 모양만 있어서
# 한글 모양을 못 찾고 자리만 잡아 네모로 그리는 겁니다.
# 해결 = 한글 모양이 든 글꼴을 쓰라고 지정. 윈도우 Malgun Gothic, 맥 AppleGothic.
# (또는 import koreanize_matplotlib - 설치가 필요한 방법)
#
# ★ 순서 함정: set_theme 이 글꼴을 sans-serif 로 되돌립니다.
#   그래서 set_theme 먼저, 글꼴은 그다음. 반대로 하면 [1] 처럼 날아갑니다.
set_korean()
print("[2] 글꼴 다시 설정:", plt.rcParams["font.family"])


# ==================================
# 3. 데이터 구조 - 숫자형과 범주형부터 가른다
# ==================================
# [배우는 것] 열마다 '숫자형인지 범주형인지' 먼저 가르기.
# [왜] 그래프 선택이 여기서 거의 결정됨. 온도는 숫자형, 라인·판정은 범주형.
# 어떤 그래프를 쓸지는 "그 열이 숫자냐 글자냐" 에서 정해집니다.
# 숫자형 = 분포로 본다 (히스토그램·박스플롯)
# 범주형 = 개수나 그룹별 값으로 본다 (countplot·barplot)
print("=" * 60)
print("[3] 오늘 쓰는 표")
# df.shape = (행 수, 열 수). isna().sum().sum() = 열별 빈칸 개수를 한 번 더 더해 표 전체 빈칸 수.
print("    shape:", df.shape, "/ 빈 칸:", int(df.isna().sum().sum()), "개")
print("    열 이름:", list(df.columns))
# select_dtypes("number") = 숫자 자료형 열만 골라 냄. 글자 열(라인·판정)은 빠짐.
print("    숫자형:", list(df.select_dtypes("number").columns))
print("    범주형:", [c for c in df.columns if c not in df.select_dtypes("number").columns])
# head(3) = 위에서 3줄만. to_string(index=False) = 왼쪽 행 번호(0,1,2) 없이 출력.
print(df.head(3).to_string(index=False))
# value_counts() = 값마다 몇 번 나왔는지 셈. 실행하면 주간 100 / 야간 99 / 특근 98.
print("    라인별:", df["라인"].value_counts().to_dict())
print("    판정별:", df["판정"].value_counts().to_dict())

lines = ["주간", "야간", "특근"]  # 그래프마다 순서를 고정하려고 적어 둡니다 (order=)
verdicts = ["정상", "이상"]


# ==================================
# 4. 분포와 히스토그램 - 칸 나누고, 세고, 막대로
# ==================================
# [배우는 것] 숫자 하나(온도)의 분포를 히스토그램으로 보는 원리.
# [왜] 평소 온도가 어디 몰리는지 알아야 '오늘 이 온도는 드물다 = 의심' 이라고 말할 수 있음.
# 분포 = 값들이 어느 구간에 얼마나 모여 있나.
# 비유: 우리 반 키는 대부분 160~175 에 모여 있고, 190 은 드뭅니다. 그 모양이 분포입니다.
#   평소에 어디 모이는지 알아야 "이 값은 드물다" 를 말할 수 있습니다.
#   분포 = 정상과 이상을 가르는 잣대.
#
# 히스토그램 3단계 - ① 범위를 같은 너비로 쪼개고 ② 칸마다 개수를 세고 ③ 그 높이로 막대
# 히스토그램 vs 막대그래프
#   히스토그램  숫자 하나의 분포 / 가로축 = 이어진 구간 / 막대가 붙어 있음
#   막대그래프  범주끼리의 크기 / 가로축 = 떨어진 범주  / 막대가 떨어져 있음
print("=" * 60)
print("[4] 히스토그램이 속으로 하는 일 - 숫자로 먼저")
# np.histogram(값들, bins=10) = 그림 없이 '칸 나누고 세기' 만 해서 숫자로 돌려줌.
#   counts = 칸마다 개수(10개), edges = 칸 경계(11개, 칸보다 1개 많음 - 울타리 기둥 세기와 같음).
#   counts, edges = ... 는 결과 두 개를 한 번에 두 변수에 나눠 담는 문법.
counts, edges = np.histogram(df["소입로온도"], bins=10)
print("    칸별 개수:", counts.tolist())
print("    칸 경계  :", [round(float(e), 1) for e in edges])
print("    개수 합  :", int(counts.sum()), "(297 이어야 합니다)")


# ==================================
# 5. histplot - data 와 x 두 개면 끝
# ==================================
# [배우는 것] sns.histplot 의 가장 기본 꼴 - data= 에 표, x= 에 열 이름.
# [언제 쓰나] 센서 하나의 값이 평소 어디에 몰리는지, 꼬리가 있는지 볼 때.
# [그림에서 읽을 것] 가로 = 값 구간, 세로 = 그 구간에 든 줄 수. 가장 높은 막대 = 가장 흔한 온도.
print("=" * 60)
print("[5] histplot 기본 - 창이 뜹니다")
# Matplotlib 이면 plt.hist(df["소입로온도"]) 처럼 값 묶음을 직접 꺼내 넘김.
# Seaborn 은 data=df 로 표를 통째로 주고 x="열 이름" 글자만 적음. 축 이름도 열 이름으로 자동.
sns.histplot(data=df, x="소입로온도")  # STEP 1 본체
plt.title("소입로온도 분포")  # STEP 2 라벨
plt.xlabel("소입로온도(℃)")
plt.ylabel("개수")
plt.show()  # STEP 3 표시
plt.close()  # 다 본 그림을 치웁니다. 안 치우면 다음 그림이 위에 겹칩니다

# 주의 1 - 열 이름은 따옴표로, 데이터에 적힌 그대로. 교재처럼 "온도" 라고 쓰면
print("[5-1] 없는 열 이름을 넣으면")
# try / except = 오류가 나도 프로그램이 멈추지 않게 잡아서 메시지만 출력.
#   실행하면 'ValueError - Could not interpret value `온도` for `x`' 가 찍힘 = 그런 열 없음.
try:
    sns.histplot(data=df, x="온도")
except ValueError as e:
    print("    ", type(e).__name__, "-", str(e)[:60])
plt.close()
# 주의 2 - x 에는 숫자형. 범주를 넣어도 오류는 안 나지만 "분포" 가 아닙니다.
# sns.xxxplot(...) 은 그림이 그려진 칸(Axes)을 돌려줌. ax 로 받아 두면 안을 들여다볼 수 있음.
# ax.patches = 그 칸에 그려진 막대(사각형)들의 목록. len 으로 막대 수를 셈.
ax = sns.histplot(data=df, x="라인")
print("[5-2] x 에 범주(라인)를 넣으면 막대", len(ax.patches), "개 - 그냥 개수 세기가 됩니다")
plt.close()
# df.columns 로 이름을 먼저 확인하는 습관. 범주는 [13] 번의 countplot 으로.


# ====================================
# 실습 1 - 첫 분포 그래프
# ====================================
# (풀이 요령) [5] 의 3단계 틀에서 열 이름·제목·단위만 바꾸면 됨.
# [문제] 제어출력의 분포를 histplot 으로 그리고 제목·축 이름을 다세요.
#        값이 어디 몰려 있는지 보세요.
sns.histplot(data=df, x="제어출력")
plt.title("제어출력 분포")
plt.xlabel("제어출력(%)")
plt.ylabel("개수")
plt.show()
plt.close()
# 교재는 종 모양(전류)이 나오는데, 제어출력은 오른쪽(80~90)에 몰리고 왼쪽 꼬리가 깁니다.


# ==================================
# 6. bins - 막대 개수. 정답은 없습니다
# ==================================
# [배우는 것] bins(칸 수)에 따라 같은 데이터가 다르게 보이는 것.
# [왜] bins 를 잘못 고르면 이상값 몇 개가 큰 막대에 묻혀 '없는 것' 처럼 보임.
# bins = 칸 수. 작으면 뭉뚱그려지고, 크면 잘게 쪼개져 빈 칸이 생깁니다.
# 300개 안팎이면 보통 15~30 이 무난. 정답 찾지 말고 이리저리 바꿔 보는 게 정상입니다.
# bins 를 안 주면 seaborn 이 알아서 정합니다.
print("=" * 60)
print("[6] bins 를 바꾸면 - 가장 높은 막대 / 빈 칸 수")
for b in (5, 20, 50):
    c, _ = np.histogram(df["소입로온도"], bins=b)
    # f"{b:>2}" = 오른쪽 정렬로 2칸 차지. 숫자 자릿수가 달라도 줄이 맞게 하는 꾸밈.
    # (c == 0).sum() = 개수가 0인 칸(빈 칸)이 몇 개인지. True 를 1 로 세는 요령.
    print(f"    bins={b:>2}  가장 높은 막대 {c.max():>3}개 / 빈 칸 {(c == 0).sum():>2}개")
ax = sns.histplot(data=df, x="소입로온도")
print("    bins 를 안 주면 seaborn 이 고른 막대 수:", len(ax.patches))
plt.close()

# plt.subplots(1, 3, figsize=(13, 3.5)) = 1행 3열, 칸 세 개짜리 도화지. figsize 는 (가로, 세로) 인치.
#   fig = 도화지 전체, axes = 칸 세 개 묶음.
fig, axes = plt.subplots(1, 3, figsize=(13, 3.5))
# zip(axes, (5, 20, 50)) = 칸과 bins 값을 짝지어 하나씩 꺼냄. (칸1,5) (칸2,20) (칸3,50)
for ax, b in zip(axes, (5, 20, 50)):
    # ax=ax = '이 칸에 그려라'. 안 주면 전부 마지막 칸 하나에 겹쳐 그려짐.
    sns.histplot(data=df, x="소입로온도", bins=b, ax=ax)
    ax.set_title(f"bins={b}")
# tight_layout() = 칸 사이 여백을 자동 조정해 제목·눈금 글자가 안 겹치게 함.
plt.tight_layout()
plt.show()
plt.close()
# bins=5  봉우리 위치만 대략. 양 끝 이상 12줄이 막대에 묻힙니다.
# bins=20 봉우리와 꼬리가 같이 보입니다.
# bins=50 빈 칸이 생겨 띄엄띄엄합니다.
# (한 화면에 여러 칸 - subplots 는 [20] 번에서 정식으로 배웁니다)


# ==================================
# 7. kde - 막대 위에 부드러운 곡선
# ==================================
# [배우는 것] kde=True 로 막대 위에 매끈한 곡선 얹기.
# [언제 쓰나] 막대가 울퉁불퉁해서 전체 모양(봉우리 1개? 2개?)이 잘 안 보일 때.
# kde = 값 하나하나 위에 작은 언덕을 올려서 합친 곡선. 분포의 전체 모양을 봅니다.
# 곡선은 '추정' 입니다. 값이 드문 곳에도 매끈하게 이어 그립니다. 정확한 개수는 막대로.
# (histplot 은 곡선을 데이터의 최소~최대 안에서 자릅니다. 아래 [7] 에서 확인)
# 봉우리가 둘이면 서로 다른 두 무리가 섞였을 수 있다는 신호입니다.
print("=" * 60)
print("[7] kde=True")
ax = sns.histplot(data=df, x="소입로온도", bins=20, kde=True)
# ax.lines[0] = 그 칸에 그려진 첫 번째 선 = kde 곡선. get_xdata/get_ydata 로 곡선 좌표를 꺼냄.
kx, ky = ax.lines[0].get_xdata(), ax.lines[0].get_ydata()
# ky.argmax() = y 가 가장 큰 자리의 번호. 그 번호의 x = 곡선 꼭대기 온도. 실행하면 859.9 도.
print("    곡선 최고점 자리:", round(float(kx[ky.argmax()]), 1), "도")
print("    곡선 왼쪽 끝 / 실제 최솟값:", round(float(kx.min()), 1), "/", df["소입로온도"].min())
plt.title("소입로온도 분포 (곡선 포함)")
plt.xlabel("소입로온도(℃)")
plt.show()
plt.close()


# ====================================
# 실습 2 - bins·kde 조절
# ====================================
# (풀이 요령) for 로 bins 만 바꿔 가며 같은 그림을 반복. f"...{b}" 로 제목에 bins 값을 넣음.
# [문제] 제어출력을 bins 10·20·40 으로 바꿔 가며 kde 와 함께 그리세요.
for b in [10, 20, 40]:
    sns.histplot(data=df, x="제어출력", bins=b, kde=True)
    plt.title(f"제어출력 분포 bins={b}")
    plt.show()
    plt.close()


# ==================================
# 8. hue - 단어 하나로 그룹별 색 나누기
# ==================================
# [배우는 것] hue= 하나로 그룹별 색 나누기.
# [언제 쓰나] '정상 줄과 이상 줄의 온도 분포가 다른가?' 처럼 그룹을 겹쳐 비교할 때.
# hue = "이 열 값에 따라 색을 나눠라". 색과 범례가 자동입니다.
# hue 에는 몇 가지로 딱 나뉘는 범주(판정·라인)만. 온도 같은 숫자를 넣으면 색이 수백 가지.
print("=" * 60)
print("[8] hue='판정'")
# hue="판정" = 판정 값에 따라 색을 나눠 칠함. 비유: 라인 A 는 파랑, 라인 B 는 주황.
# hue_order=verdicts = 색·범례 순서를 [정상, 이상] 으로 고정. 안 주면 데이터에 나온 순서대로.
ax = sns.histplot(data=df, x="소입로온도", hue="판정", hue_order=verdicts, kde=True)
# [... for l in ax.lines] = 선마다 최고 높이를 꺼내 리스트로 만드는 한 줄 반복(리스트 컴프리헨션).
print("    곡선 두 개의 최고 높이:", [round(float(l.get_ydata().max()), 2) for l in ax.lines])
plt.title("판정별 소입로온도 분포")
plt.show()
plt.close()
# ★ 함정 - 이상 곡선이 바닥에 깔려 안 보입니다. 정상 285줄, 이상 12줄이라서
#   y축이 '개수' 면 12줄은 막대가 낮을 수밖에 없습니다.
#   stat="density" + common_norm=False = "그룹마다 따로 100% 로 맞춰라"
# stat="density" = 세로축을 '개수' 대신 '밀도'(넓이 합이 1)로. common_norm=False = 그룹마다 따로 1로 맞춤.
#   결과: 12줄짜리 이상 그룹도 285줄 정상 그룹과 같은 키 높이로 비교 가능.
ax = sns.histplot(data=df, x="소입로온도", hue="판정", hue_order=verdicts, kde=True, stat="density", common_norm=False)
print("[8-1] 그룹마다 따로 맞추면:", [round(float(l.get_ydata().max()), 2) for l in ax.lines])
plt.title("판정별 소입로온도 - 그룹마다 따로 (밀도)")
plt.show()
plt.close()
# 이제 이상 곡선이 853 근처와 868 근처에 봉우리 두 개로 보입니다. [0] 번의 그 모양.
# 곡선 순서는 [이상, 정상] 입니다. 12줄짜리 곡선이 0.42 -> 0.07 로, 밀도 자로 바뀐 것.


# ==================================
# 9. 분포 읽기 - 중심 · 퍼짐 · 치우침
# ==================================
# [배우는 것] 분포를 말로 설명하는 세 단어 - 중심·퍼짐·치우침.
# [왜] 리포트에 '그림 참고' 대신 '중심 859.7도, 왼쪽 꼬리' 처럼 숫자로 적을 수 있게.
# 어떤 분포든 세 가지를 체크리스트처럼 봅니다.
#   중심   막대가 가장 높은 곳. 값이 가장 많이 모인 자리
#   퍼짐   좁으면 일정하게 돈다, 넓으면 들쭉날쭉
#   치우침 한쪽 꼬리가 길면 드문 극단값이 있다는 신호
# 치우침(skew) = 0 이면 좌우 대칭. 음수면 왼쪽 꼬리, 양수면 오른쪽 꼬리가 깁니다.
print("=" * 60)
print("[9] 세 가지 체크")
for col in ("소입로온도", "제어출력"):
    s = df[col]
    # s.median() 중앙값 / s.std() 표준편차(평균에서 평균적으로 얼마나 떨어졌나) / s.skew() 치우침
    # :>6.1f = 오른쪽 정렬 6칸, 소수 첫째 자리까지.
    print(
        f"    {col:<6} 중심(중앙값) {s.median():>6.1f} / 퍼짐(표준편차) {s.std():>5.2f}"
        f" / 치우침 {s.skew():>5.2f}"
    )
print("    제어출력 50 미만:", int((df["제어출력"] < 50).sum()), "줄 <- 왼쪽 꼬리")
# 소입로온도는 거의 대칭(-0.11), 제어출력은 왼쪽 꼬리가 깁니다(-1.85).
# 교재에선 진동의 '오른쪽' 꼬리였고, 우리 데이터에선 제어출력의 '왼쪽' 꼬리입니다.
# 꼬리 끝에 멀리 떨어진 값들 = 다음에 볼 이상치. 박스플롯에서 더 또렷해집니다.


# ====================================
# 실습 3 - 판정별 분포 비교 / 실습 4 - 여러 센서 한 번에
# ====================================
# (풀이 요령) [8-1] 의 histplot 에서 x 만 제어출력으로. 문제 4 는 (열 이름, 단위) 짝을 for 로 돌림.
# [문제 3] x=제어출력, hue=판정, kde 를 주고 이상이 어느 쪽에 치우쳤는지 보세요.
sns.histplot(data=df, x="제어출력", hue="판정", hue_order=verdicts, kde=True, stat="density", common_norm=False)
plt.title("판정별 제어출력 분포")
plt.xlabel("제어출력(%)")
plt.show()
plt.close()
# 이상은 100 근처와 0 근처 양 끝에 있습니다. 출력이 한계까지 간 줄입니다.

# [문제 4] 열 이름과 단위 목록을 for 로 돌며 분포를 차례로 그리세요.
# for col, unit in [(...), (...)] = 짝으로 된 목록을 꺼내며 두 변수에 나눠 담음.
for col, unit in [("소입로온도", "℃"), ("제어출력", "%"), ("세정기", "")]:
    sns.histplot(data=df, x=col, bins=20, kde=True)
    plt.title(f"{col} 분포")
    # A if 조건 else B = 조건이 참이면 A, 아니면 B. 한 줄짜리 if.
    plt.xlabel(f"{col}({unit})" if unit else col)  # 단위를 모르는 열은 이름만
    plt.show()
    plt.close()
# 세정기는 이 파일에 단위가 적혀 있지 않습니다. 모르는 단위는 지어 붙이지 않습니다.


# ==================================
# 10. 박스플롯 읽기 - 중앙값, 사분위수, IQR
# ==================================
# [배우는 것] 박스플롯을 그리기 전에 그 재료(중앙값·Q1·Q3·IQR)를 손으로 계산.
# [왜] 상자와 점이 어떤 규칙으로 정해지는지 알아야 그림을 믿고 읽을 수 있음.
# 히스토그램은 모양은 보여 주지만 "어디까지가 정상" 이라고 딱 잘라 말하기 애매합니다.
# 박스플롯 = 분포 요약 + 이상치 표시를 한 장에. 정상은 상자 안, 이상은 바깥 점.
#
# 중앙값 = 줄 세웠을 때 정확히 가운데 값. 이상치 하나에 안 흔들립니다.
print("=" * 60)
print("[10] 평균 vs 중앙값 (교재 예시)")
# pd.Series = 이름표 붙은 숫자 한 줄. 표(DataFrame)의 열 하나와 같은 모양.
ex = pd.Series([2.0, 2.1, 2.2, 2.3, 8.0])
print("    값:", ex.tolist(), "/ 평균", round(ex.mean(), 2), "/ 중앙값", ex.median())
# 8.0 하나가 평균을 3.32 로 끌어올렸습니다. 중앙값은 2.2 그대로.

# Q1 = 25% 지점, Q3 = 75% 지점. IQR = Q3 - Q1 = 가운데 절반이 든 폭.
# 수염 끝 = Q1 - 1.5 x IQR, Q3 + 1.5 x IQR. 그 밖은 점(이상치). 교재 16단원 IQR 과 같은 규칙.
# 박스플롯의 네 부분 - ① 상자(Q1~Q3) ② 가운데 선(중앙값) ③ 수염(정상의 끝) ④ 점(이상치)
print("[10-1] 제어출력의 상자를 손으로 계산")
s = df["제어출력"]
# quantile(0.25) = 줄 세웠을 때 아래에서 25% 지점 값. quantile(0.5) 이면 중앙값과 같음.
q1, q3 = s.quantile(0.25), s.quantile(0.75)
iqr = q3 - q1
lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print(f"    Q1 {q1:.1f} / 중앙값 {s.median():.1f} / Q3 {q3:.1f} / IQR {iqr:.1f}")
print(f"    수염 한계 {lo:.2f} ~ {hi:.2f}")
# (s < lo).sum() = 아래 한계보다 작은 값이 몇 개인지. 실행하면 아래 16개, 위 0개.
print("    아래로 벗어난 점:", int((s < lo).sum()), "개 / 위로:", int((s > hi).sum()), "개")


# ==================================
# 11. boxplot - 단일 센서는 y 에 숫자
# ==================================
# [배우는 것] sns.boxplot 으로 센서 하나의 상자 그림 그리기.
# [언제 쓰나] '이 센서의 정상 범위는 어디까지고, 튀는 값은 몇 개인가' 를 한 장으로 볼 때.
# [그림에서 읽을 것] 상자 가운데 선 = 중앙값, 상자 위아래 = Q3·Q1, 수염 = 정상 끝,
#   수염 밖 점 = 튀는 값(이상치 후보). 제어출력은 아래쪽(출력이 확 떨어진 시점)에 점이 몰림.
# 사분위수를 직접 계산할 필요 없이 함수 하나가 다 합니다.
# histplot 은 x 에 숫자, 단일 boxplot 은 y 에 숫자. 둘 다 숫자형을 보고 위치만 다릅니다.
print("=" * 60)
print("[11] 제어출력 박스플롯")
# y="제어출력" 이면 세로 상자 하나. x= 에 넣으면 같은 상자가 가로로 누움.
ax = sns.boxplot(data=df, y="제어출력")
print("    그림에 찍힌 이상치 점:", len(ax.lines[-1].get_ydata()), "개 <- [10-1] 과 같아야 합니다")
plt.title("제어출력 박스플롯")
plt.ylabel("제어출력(%)")
plt.show()
plt.close()
# ax.lines[-1] = 박스플롯이 그린 선 중 마지막이 이상치 점 묶음입니다.

# 주의 - 결측치는 알아서 빼고 그립니다. 오류가 안 나서 모르고 지나가기 쉽습니다.
print("[11-1] 빈 칸이 섞여 있으면")
holes = df.copy()
# holes.loc[:4, "제어출력"] = loc 은 끝 번호(4)를 포함함. 그래서 0~4 = 5칸. np.nan = 빈칸 표시.
holes.loc[:4, "제어출력"] = np.nan  # 일부러 5칸을 비웁니다
ax = sns.boxplot(data=holes, y="제어출력")
# count() = 빈칸 빼고 실제 값이 있는 개수. 297 - 5 = 292.
print("    빈 칸", int(holes["제어출력"].isna().sum()), "개 / 오류 없이 그려짐 / 쓴 값", int(holes["제어출력"].count()), "개")
plt.close()
# 범주(라인·판정)를 y 에 단독으로 넣으면 의미 있는 상자가 안 나옵니다. 범주는 나누는 용도.


# ====================================
# 실습 5 - 단일 센서 박스플롯
# ====================================
# (풀이 요령) 점 묶음(ax.lines[-1])을 꺼내 중앙값보다 크면 위, 작으면 아래로 셈.
# [문제] 세정기를 박스플롯으로 그리고 위·아래 이상치 점이 몇 개인지 세세요.
ax = sns.boxplot(data=df, y="세정기")
pts = ax.lines[-1].get_ydata()
print("[실습 5] 세정기 이상치: 위", int((pts > df["세정기"].median()).sum()), "/ 아래", int((pts < df["세정기"].median()).sum()))
plt.title("세정기 박스플롯")
plt.ylabel("세정기")
plt.show()
plt.close()


# ==================================
# 12. 범주별 박스플롯 - x 에 범주, y 에 숫자
# ==================================
# [배우는 것] x 에 범주(라인), y 에 숫자(세정기)를 주면 라인마다 상자가 나란히 나옴.
# [언제 쓰나] '어느 라인이 유독 들쭉날쭉한가' 처럼 그룹 간 퍼짐을 비교할 때. 상자가 길수록 불안정.
# 그룹을 나란히 놓으면 "어디를 먼저 볼지" 우선순위가 그림에서 나옵니다.
# histplot 은 x 에 숫자, 범주별 boxplot 은 x 에 범주. 헷갈리지 않기.
print("=" * 60)
print("[12] 라인별 세정기")
# order=lines = 가로축 범주 순서를 [주간, 야간, 특근] 으로 고정. 안 주면 데이터 순서라 그림마다 바뀔 수 있음.
sns.boxplot(data=df, x="라인", y="세정기", order=lines)
plt.title("라인별 세정기 분포")
plt.show()
plt.close()
# reindex(lines) = 결과 줄 순서를 lines 순서로 다시 맞춤 (groupby 는 가나다 순으로 정렬해 버림).
print("    중앙값:", df.groupby("라인")["세정기"].median().reindex(lines).to_dict())
print("    IQR   :", (df.groupby("라인")["세정기"].quantile(0.75) - df.groupby("라인")["세정기"].quantile(0.25)).reindex(lines).round(2).to_dict())
# 중앙값은 66~67 로 비슷한데 상자 높이(IQR)가 라인마다 다릅니다. 야간이 가장 좁습니다.

# hue 를 더하면 라인 x 판정 이중 비교. 라인마다 정상·이상 상자가 두 개씩.
# boxplot 에서도 hue 는 같은 뜻. 라인 한 칸 안에 정상·이상 상자가 색 나눠 나란히.
sns.boxplot(data=df, x="라인", y="소입로온도", hue="판정", order=lines, hue_order=verdicts)
plt.title("라인별 · 판정별 소입로온도")
plt.show()
plt.close()
# 한 라인에만 있는 패턴은 우연일 수 있습니다. 모든 라인에서 반복되면 믿을 만한 신호.
# 여기선 세 라인 모두 이상 상자가 정상 상자보다 아래로 넓게 퍼져 있습니다.
# 단, 상자가 많아지면 복잡해집니다. 기준이 분명할 때만 hue 를 더합니다.


# ====================================
# 실습 6 - 범주별 박스플롯 비교
# ====================================
# (풀이 요령) [12] 의 두 그림과 같은 꼴. y 열만 바꾸면 됨.
# [문제] 라인별 소입로온도 상자를 그리고, 판정을 hue 로 더해 다시 그리세요.
sns.boxplot(data=df, x="라인", y="소입로온도", order=lines)  # 라인별
plt.title("라인별 소입로온도 분포")
plt.show()
plt.close()
sns.boxplot(data=df, x="라인", y="제어출력", hue="판정", order=lines, hue_order=verdicts)  # 교차
plt.title("라인별 · 판정별 제어출력 비교")
plt.show()
plt.close()


# ==================================
# 13. countplot 과 barplot - 개수냐 평균이냐
# ==================================
# [배우는 것] 범주형을 막대로 그리는 두 가지 - countplot(개수), barplot(평균).
# [언제 쓰나] 라인별 생산 건수 비교는 countplot, 라인별 평균 센서값 비교는 barplot.
# "주간 라인이 야간 라인보다 크다" 는 말은 어색합니다. 범주엔 '분포' 가 안 어울려요.
# 범주형은 두 방식으로 봅니다.
#   countplot  범주별 '개수'   x 만 주면 알아서 셉니다
#   barplot    범주별 '평균'   x(범주)와 y(숫자) 둘 다
# 가장 확실한 구분 = y 가 필요한가. 생김새가 같은 막대라 그림만으론 구분이 안 됩니다.
print("=" * 60)
print("[13] countplot - 라인별 개수")
# countplot 은 y 를 안 줌. 범주마다 줄 수를 직접 세서 막대로. value_counts() 를 그림으로 한 것.
ax = sns.countplot(data=df, x="라인", order=lines)
# p.get_height() = 막대 높이. 실행하면 [100, 99, 98].
print("    막대 높이:", [int(p.get_height()) for p in ax.patches])
plt.title("라인별 데이터 개수")
plt.show()
plt.close()
ax = sns.countplot(data=df, x="판정", order=verdicts)
print("    판정 막대:", [int(p.get_height()) for p in ax.patches], "<- 한쪽 치우침(불균형)이 바로 보입니다")
plt.close()

print("[13-1] barplot - 라인별 평균 세정기")
# barplot(x=범주, y=숫자) = 범주마다 y 평균을 막대 높이로. 막대 위 가는 세로선 = 오차선.
ax = sns.barplot(data=df, x="라인", y="세정기", order=lines, seed=0)
print("    막대 높이(평균):", [round(float(p.get_height()), 2) for p in ax.patches])
# np.ptp = 최댓값 - 최솟값(peak to peak). 오차선 위끝 - 아래끝 = 오차선 길이.
print("    오차선 길이    :", [round(float(np.ptp(l.get_ydata())), 2) for l in ax.lines])
plt.title("라인별 평균 세정기")
plt.show()
plt.close()
# 막대 높이는 평균(합계·중앙값 아님). 막대 위 가는 선 = 오차 범위(기본 95% 신뢰구간).
#   길면 그 평균이 덜 확실, 짧으면 꽤 믿을 만. 야간이 가장 짧고 특근이 가장 깁니다.
#   12번 상자 높이와 같은 순서죠. 흩어진 그룹일수록 평균이 덜 확실합니다.
# seed=0 = 오차선을 만들 때 쓰는 무작위 뽑기를 고정. 빼면 실행마다 오차선이 아주 조금 달라집니다.
# ★ 함정 - "라인별 세정기" 를 막연히 countplot 으로 그리면 세정기 값은 무시하고 개수만 셉니다.
#   "몇 개인가" 면 countplot, "평균이 얼마인가" 면 barplot.


# ==================================
# 14. palette - 색만 바꾸려면 hue 와 legend=False
# ==================================
# [배우는 것] 색 묶음(palette)을 바꾸는 요즘 방식.
# [왜] 예전 코드(palette 만 쓰기)를 그대로 따라 치면 경고가 뜸. 곧 오류가 될 예정.
# palette = 색 묶음 이름("Set2", "pastel" 등).
# 예전엔 palette 만 써도 됐는데, 지금은 경고가 뜨고 0.14 에서 없어질 예정입니다.
# 이유: palette 만 주면 "무엇 기준으로 색을 나눌지" 가 모호했기 때문.
print("=" * 60)
print("[14] palette 만 쓰면")
# warnings.catch_warnings(record=True) = 경고를 화면에 바로 찍지 말고 caught 목록에 모아 두라는 뜻.
# simplefilter("always") = 같은 경고도 매번 잡게. 실행하면 FutureWarning 한 줄이 찍힘.
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    sns.countplot(data=df, x="라인", order=lines, palette="Set2")
plt.close()
for w in caught:
    print("    ", w.category.__name__, "-", str(w.message).strip()[:70])

# 새 방식 두 가지
#   ① 색만 바꾸기       hue = x 와 같은 열 + legend=False (가로축이 이미 이름을 알려 줌)
#   ② 기준으로 색 나누기 hue = 다른 열(판정) + 범례 유지 (범례가 색 뜻을 알려 줌)
# legend=False = 범례(색 설명 상자) 끄기. x 축에 이미 라인 이름이 있으니 범례는 중복.
sns.countplot(data=df, x="라인", order=lines, hue="라인", palette="Set2", legend=False)
plt.title("라인별 데이터 개수 (색만 바꾸기)")
plt.show()
plt.close()


# ====================================
# 실습 7 - countplot·barplot / 실습 8 - 라인별 이상 비율
# ====================================
# (풀이 요령) [14] 의 새 방식(hue=x 와 같은 열 + palette + legend=False)을 그대로 적용.
# [문제 7] 라인별 개수는 countplot, 라인별 평균 제어출력은 barplot. 색은 hue+palette, 범례 끄기.
sns.countplot(data=df, x="라인", order=lines, hue="라인", palette="Set2", legend=False)
plt.title("라인별 데이터 개수")
plt.show()
plt.close()
sns.barplot(data=df, x="라인", y="제어출력", order=lines, hue="라인", palette="pastel", legend=False, seed=0)
plt.title("라인별 평균 제어출력")
plt.ylabel("제어출력(%)")
plt.show()
plt.close()

# [문제 8] countplot 에 hue=판정. groupby + unstack 으로 라인 x 판정 표도 만드세요.
sns.countplot(data=df, x="라인", hue="판정", order=lines, hue_order=verdicts)
plt.title("라인별 정상 · 이상 개수")
plt.show()
plt.close()
# groupby(["라인", "판정"]).size() = (라인, 판정) 짝마다 줄 수. 결과는 두 겹 이름표의 긴 한 줄.
#   unstack 으로 판정을 열로 펼치면 엑셀 교차표 모양이 됨.
cross = df.groupby(["라인", "판정"]).size().unstack(fill_value=0).reindex(lines)
print("[실습 8] 라인 x 판정 개수")
print(cross)
# cross.sum(axis=1) = 가로로 더하기(라인별 합계). axis=0 이면 세로로 더함.
# 실행하면 주간 7.0% / 야간 3.0% / 특근 2.0%.
print("    이상 비율(%):", (cross["이상"] / cross.sum(axis=1) * 100).round(1).to_dict())
# unstack = 두 겹 인덱스의 안쪽(판정)을 열로 펼치기. fill_value=0 = 없는 칸은 0.
# 그림에서 이상 막대는 바닥에 붙어 거의 안 보입니다. 그래서 표와 비율을 같이 봅니다.


# ==================================
# 15. 산점도 - 두 변수가 같이 움직이나
# ==================================
# [배우는 것] 숫자 두 개(온도·출력)의 관계를 산점도로 보기.
# [언제 쓰나] '온도가 오르면 출력은 어떻게 되나' 처럼 센서 둘이 같이 움직이는지 볼 때.
# [그림에서 읽을 것] 점 무리가 기울어진 방향(관계 방향)과 띠의 두께(관계 강도).
# 지금까지는 열 하나씩(단변량). 이제 둘을 함께(이변량) 봅니다.
# 관계 = 한 값이 변할 때 다른 값도 함께 변하나.
#   쓸모 셋 - ① 한 센서로 다른 센서를 짐작 ② 평소 관계가 깨지면 그 자체가 이상 신호
#             ③ 어떤 조건이 겹칠 때 고장이 나는지
# 산점도 = 측정값 한 줄을 점 하나로. 가로 = 한 변수, 세로 = 다른 변수. 297줄이면 점 297개.
# 점들의 모양 세 가지 - 오른쪽 위로(양) / 동그랗게 흩어짐(없음) / 오른쪽 아래로(음)
print("=" * 60)
print("[15] 소입로온도와 제어출력")
# scatterplot(x=숫자, y=숫자) = 줄 하나당 점 하나. plt.scatter 와 같지만 data= 와 열 이름으로 씀.
ax = sns.scatterplot(data=df, x="소입로온도", y="제어출력")
# ax.collections[0] = 점 묶음. get_offsets() = 점들의 (x, y) 좌표. 개수 = 297.
print("    찍힌 점:", len(ax.collections[0].get_offsets()), "개")
plt.title("소입로온도와 제어출력의 관계")
plt.xlabel("소입로온도(℃)")
plt.ylabel("제어출력(%)")
plt.show()
plt.close()
# 오른쪽 아래로 내려갑니다 = 음의 관계. 온도가 높으면 출력을 줄이고, 낮으면 출력을 올립니다.
# 관행: 원인 쪽을 x, 결과 쪽을 y. 축을 바꿔도 관계는 같고 읽는 관점만 달라집니다.
# histplot 은 x 하나, scatterplot 은 x·y 둘 다 숫자형.

# 점이 겹치면 alpha(투명도). 몰린 곳은 진하게, 흩어진 곳은 연하게 → 밀도까지 보입니다.
# 범주를 x 에 넣으면 세로줄 세 개로 늘어설 뿐. 범주는 hue 자리에.
# alpha=0.5 = 반투명. 0 이면 안 보이고 1 이면 불투명. 점이 겹친 곳일수록 진해짐.
sns.scatterplot(data=df, x="소입로온도", y="세정기", alpha=0.5)
plt.title("소입로온도와 세정기 (alpha=0.5)")
plt.show()
plt.close()
# 이쪽은 방향 없이 흩어집니다 = 관계 없음.


# ==================================
# 16. hue 로 위험 영역 찾기 · 관계의 강도
# ==================================
# [배우는 것] 산점도에 hue=판정 을 더해 이상 줄이 몰리는 '위험 영역' 찾기.
# [왜] 위험 영역을 알면 센서값만 보고 이상을 미리 경고하는 규칙을 만들 수 있음(예측 AI 의 출발점).
print("=" * 60)
print("[16] 판정별 산점도")
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", hue_order=verdicts)
plt.title("판정별 소입로온도-제어출력")
plt.show()
plt.close()
bad = df[df["판정"] == "이상"]
# (조건1) & (조건2) = 둘 다 참인 줄. 조건마다 괄호 필수 - 빼면 계산 순서가 꼬여 오류.
print("    이상 12줄 중 '저온 & 출력 95 이상':", int(((bad["소입로온도"] < 855.3) & (bad["제어출력"] >= 95)).sum()))
print("    이상 12줄 중 '고온 & 출력 10 이하':", int(((bad["소입로온도"] > 866) & (bad["제어출력"] <= 10)).sum()))
# 이상 점이 왼쪽 위(저온·출력 최대)와 오른쪽 아래(고온·출력 최소) 두 구석에 몰립니다.
# 위험 영역 = 불량이 모이는 좌표대. 센서값이 그 영역에 들어가면 미리 경고할 수 있습니다.
# 출력을 끝까지 올려도(내려도) 온도를 못 맞춘 줄로 읽힙니다.
#
# 방향만 보지 말고 강도도. 점이 한 줄로 빽빽하면 강한 관계, 넓게 퍼지면 약한 관계.
# 온도-제어출력은 띠처럼 좁고(강함), 온도-세정기는 구름처럼 퍼졌습니다(없음).


# ====================================
# 실습 1·2 (18_02) - 두 변수 관계 / 판정별 패턴
# ====================================
# (풀이 요령) [15]·[16] 과 같은 꼴. x·y 열 이름만 바꿈.
# [문제 1] 소입로온도와 건조출력을 alpha=0.5 로 그리고 방향을 읽으세요.
sns.scatterplot(data=df, x="소입로온도", y="건조출력", alpha=0.5)
plt.title("소입로온도와 건조출력의 관계")
plt.xlabel("소입로온도(℃)")
plt.ylabel("건조출력(%)")
plt.show()
plt.close()
# [문제 2] 제어출력과 CP값에 hue=판정. 이상 점이 몰린 영역이 있나요?
sns.scatterplot(data=df, x="제어출력", y="CP값", hue="판정", hue_order=verdicts)
plt.title("판정별 제어출력-CP값")
plt.show()
plt.close()
# 이상 점은 제어출력 양 끝에만 있고 CP값 쪽으로는 따로 몰리지 않습니다.


# ==================================
# 17. 상관계수 - 관계를 숫자 하나로
# ==================================
# [배우는 것] 산점도의 기울기·두께를 숫자 하나(상관계수)로 바꾸기.
# [왜] 센서가 많으면 산점도를 다 그릴 수 없음. 숫자로 먼저 추려서 볼 짝을 고름.
# 상관계수 = 두 변수 관계를 -1 ~ +1 숫자 하나로.
#   부호 = 방향 (+ 같이 오름, - 반대로)   크기 = 강도 (1 에 가까울수록 강함)
#   절댓값 0.7 이상 강함 / 0.4~0.7 중간 / 0.2~0.4 약함 / 그 아래는 거의 없음
# ★ 상관 ≠ 원인. 같이 움직인다는 것뿐, 누가 누구를 바꿨는지는 안 알려 줍니다.
print("=" * 60)
print("[17] 짝마다 상관계수")
for a, b in [("소입로온도", "제어출력"), ("소입로온도", "세정기"), ("건조출력", "CP값")]:
    # df[a].corr(df[b]) = 두 열 사이 상관계수(피어슨). 실행하면 소입로온도-제어출력 -0.74.
    print(f"    {a}-{b}: {df[a].corr(df[b]):.2f}")
# 교재 데이터엔 양의 관계(온도-전류 0.51)가 있었는데, 이 파일엔 뚜렷한 양의 관계 짝이 없습니다.

print("[17-1] df.corr - 모든 짝을 한 번에 (상관행렬)")
corr = df.corr(numeric_only=True)
print(corr.round(2))
# numeric_only=True = 글자 열(라인·판정)은 빼고 계산. 숫자 열 5개 → 짝 10개.
# 규칙 둘 - ① 대각선은 항상 1 (자기 자신)  ② 대각선 기준 위아래 대칭. 절반만 보면 됩니다.
# np.diag = 대각선 값만 꺼냄. corr.T = 행과 열을 뒤집은 표(전치). 원래 표와 같으면 대칭.
print("    대각선:", np.diag(corr).tolist(), "/ 대칭인가:", bool((corr == corr.T).all().all()))


# ==================================
# 18. heatmap - 상관행렬을 색으로
# ==================================
# [배우는 것] 상관행렬을 heatmap 으로 색칠해 강한 짝을 한눈에 찾기.
# [언제 쓰나] 센서 5개 이상의 관계를 한 장에 볼 때. 설비 센서 수십 개를 고를 때 특히 유용.
# [그림에서 읽을 것] 진한 빨강 = 같이 오름, 진한 파랑 = 반대로 움직임, 흰색 = 관계 거의 없음.
#   여기선 소입로온도-제어출력 칸만 진한 파랑(-0.74), 나머지는 거의 흰색.
# 칸이 25개만 돼도 숫자로는 어디가 강한지 한눈에 안 보입니다. 색으로 칠하면 보입니다.
# heatmap(열 지도) = 표의 각 칸을 값에 따라 색칠한 그림.
# ★ heatmap 에는 원본 df 가 아니라 corr(상관행렬)를 넣습니다. 가장 헷갈리는 부분.
print("=" * 60)
print("[18] 원본 df 를 넣으면")
try:
    # 원본 df 엔 글자 열(라인 '주간')이 있어 숫자로 못 바꿈 -> ValueError. 그래서 corr 를 넣음.
    sns.heatmap(df)
except ValueError as e:
    print("    ", type(e).__name__, "-", e)
plt.close()

# plt.figure(figsize=(8, 6)) = 새 도화지 한 장을 이 크기로. subplots 의 칸 하나짜리 버전.
plt.figure(figsize=(8, 6))  # 변수가 많으면 칸이 작아지니 크게. (8,6) 또는 (10,8)
sns.heatmap(corr)
plt.title("센서 상관관계 (기본)")
plt.show()
plt.close()

# 완성형 한 세트
#   annot=True       칸에 숫자 켜기
#   fmt=".2f"        소수 둘째 자리. 안 주면 길게 나와 지저분합니다
#   cmap="coolwarm"  빨강 = 양, 파랑 = 음
#   center=0         0 을 색의 한가운데(흰색)로
print("[18-1] annot · fmt · cmap · center")
plt.figure(figsize=(8, 6))
ax = sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
# ax.texts = 칸 안에 적힌 글자들. 5x5 = 25개.
print("    칸에 적힌 숫자:", len(ax.texts), "개 / 첫 칸:", ax.texts[0].get_text())
plt.title("센서 상관관계")
plt.show()
plt.close()
# ★ center=0 을 빼면 표 안의 최소(-0.74)~최대(1)로 색을 늘립니다.
#   그러면 0 근처(관계 없음) 칸이 흰색이 아니라 색이 들어가 '뭔가 있는 것처럼' 보입니다.
ax = sns.heatmap(corr, cmap="coolwarm")
# ax.collections[0].norm.vmin / vmax = 색 막대의 맨 아래·맨 위 값. center 가 없으면 -0.74 ~ 1.0.
print("    center 없을 때 색 범위:", round(ax.collections[0].norm.vmin, 2), "~", round(ax.collections[0].norm.vmax, 2))
plt.close()


# ====================================
# 실습 3 (18_02) - 상관 heatmap 과 강한 짝
# ====================================
# [문제] 완성형 heatmap 을 그리고(= [18-1] 그림), 대각선을 뺀 짝 중 절댓값이 큰 순서로 3개를 찍으세요.
# (풀이 요령) 대각선 위 절반 칸만 for 두 번으로 돌며 (열1, 열2, 값) 을 모으고 절댓값 큰 순 정렬.
pairs = []
cols = list(corr.columns)
for i in range(len(cols)):
    for j in range(i + 1, len(cols)):  # 대각선 위 절반만 (규칙 ② 대칭)
        pairs.append((cols[i], cols[j], corr.iloc[i, j]))
# sort(key=lambda t: -abs(t[2])) = 각 짝의 세 번째 값(상관계수) 절댓값이 큰 것부터.
#   lambda = 이름 없는 한 줄 함수. 마이너스를 붙여 '큰 순서(내림차순)' 로 만든 요령.
pairs.sort(key=lambda t: -abs(t[2]))
print("[실습 3] 강한 짝 3개")
for a, b, r in pairs[:3]:
    print(f"    {a}-{b}: {r:.2f}")


# ==================================
# 19. 어떤 그래프를 언제 쓰나 - 치트시트
# ==================================
# [배우는 것] 오늘 나온 그래프 6개를 '무엇을 보나 + 열 종류' 로 고르는 표.
# [왜] 실무에선 함수 이름보다 '이 질문엔 어떤 그림?' 을 먼저 떠올려야 함.
# 두 가지만 따지면 정해집니다 - ① 무엇을 보려나(분포·비교·관계) ② 숫자형이냐 범주형이냐
print("=" * 60)
print("[19] 그래프 고르기")
cheat = [
    ("분포 모양", "숫자 1개", "histplot"),
    ("요약·이상치", "숫자 1개", "boxplot"),
    ("범주별 개수", "범주", "countplot"),
    ("범주별 평균", "범주+숫자", "barplot"),
    ("두 변수 관계", "숫자 2개", "scatterplot"),
    ("여러 변수 관계", "숫자 여러 개", "heatmap"),
]
for what, kind, func in cheat:
    # :<8 = 왼쪽 정렬로 8칸. 한글은 폭이 2칸이라 출력 줄이 살짝 어긋날 수 있음(정상).
    print(f"    {what:<8} | {kind:<7} | {func}")


# ==================================
# 20. 시각화 리포트 - 그래프 여러 장을 한 이야기로
# ==================================
# [배우는 것] 그래프 여러 장을 subplots 로 한 화면에 모으기.
# [왜] 보고받는 사람은 그림 10장을 넘겨 보지 않음. 한 장에 이야기가 이어져야 함.
# EDA(탐색적 데이터 분석) = 그래프로 분포·이상치·관계를 보며 패턴을 찾는 과정.
# 시각화 리포트 = 그 발견을 그래프와 함께 정리한 보고서. 그래프는 수단, 전달이 목적.
# 좋은 리포트 = 그래프 수가 아니라 메시지가 분명한 것.
#
# 구성 순서 (큰 그림 → 자세히)
#   STEP 1 전체 파악    countplot          데이터 규모·범주별 개수
#   STEP 2 한 변수씩    histplot·boxplot   정상 범위와 이상치
#   STEP 3 범주별 비교  boxplot(hue)·barplot
#   STEP 4 변수 관계    scatterplot·heatmap
# 라벨 - 제목·x축·y축 셋 다, 단위까지. "온도 분포" 보다 "온도 분포 - 정상 범위 확인".
#
# 여러 그래프를 한 화면에 = subplots
#   fig, axes = plt.subplots(행, 열, figsize=(가로, 세로))
#   sns.함수(..., ax=axes[0])   <- ax= 로 "이 칸에 그려라"
#   칸 제목은 ax.set_title, 전체 제목은 fig.suptitle
#   마지막에 plt.tight_layout() - 빼면 칸끼리 붙어 제목이 겹칩니다
print("=" * 60)
print("[20] subplots 1x2")
# fig, (ax1, ax2) = ... = 칸 두 개를 바로 두 변수에 나눠 받음. axes[0], axes[1] 과 같은 것.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
sns.histplot(data=df, x="소입로온도", ax=ax1)
sns.boxplot(data=df, x="라인", y="제어출력", order=lines, ax=ax2)
ax1.set_title("소입로온도 분포")
ax2.set_title("라인별 제어출력")
# fig.suptitle = 도화지 전체 맨 위 큰 제목. ax.set_title 은 칸 하나의 제목.
fig.suptitle("열처리 공정 한눈에")
plt.tight_layout()
# fig.axes = 도화지에 있는 칸 목록. 실행하면 2.
print("    칸 개수:", len(fig.axes))
plt.show()
plt.close()


# ==================================
# 21. 파일로 저장 - savefig 는 show 보다 먼저
# ==================================
# [배우는 것] 그림을 png 파일로 저장하는 법과 순서 함정.
# [왜] 리포트·메일에 붙이려면 파일이 있어야 함. 순서가 틀리면 오류 없이 빈 그림이 저장됨.
# plt.savefig("이름.png", dpi=150, bbox_inches="tight")
#   dpi = 선명도 (150 또는 300)   bbox_inches="tight" = 바깥 여백 잘라내기
#   형식 - png 리포트용(글자 또렷) / jpg 용량 작음(사진) / pdf 인쇄용(벡터)
# ★ 순서 - 그리기 → savefig → show. show 가 창을 닫으면서 그림을 비웁니다.
#   그 뒤에 savefig 하면 빈 그림이 저장됩니다. 창 닫기를 plt.close() 로 흉내 내 봅니다.
print("=" * 60)
print("[21] 저장 순서")
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
good = os.path.join(OUT, "21_먼저저장.png")
# savefig = 지금 그림을 파일로. 확장자(.png/.jpg/.pdf)를 보고 형식을 알아서 정함.
plt.savefig(good, dpi=150, bbox_inches="tight")  # 그린 뒤 바로 저장
plt.close()  # show 로 창을 닫은 것과 같은 상태
late = os.path.join(OUT, "21_나중저장.png")
plt.savefig(late, dpi=150, bbox_inches="tight")  # 그림이 비워진 뒤 저장
plt.close()
# os.path.getsize = 파일 크기(바이트). // 1024 = KB 로 바꾸고 소수점 버림. 실행하면 48 KB vs 4 KB.
print("    먼저 저장:", os.path.getsize(good) // 1024, "KB")
print("    나중 저장:", os.path.getsize(late) // 1024, "KB <- 빈 그림")


# ==================================
# 22. 리포트를 쓰는 법 - 고르고, 문장으로, 단정하지 않기
# ==================================
# [배우는 것] 그림을 '읽는 사람에게 전달되는 문장' 으로 바꾸는 법.
# [왜] 숫자와 그림만 던지면 해석이 사람마다 달라짐. 사실 -> 의미 -> 행동 순으로 적으면 오해가 줄어듦.
# 고르기 - EDA 에서 그린 수십 장을 다 넣지 않습니다. 발견을 담은 그래프만.
# 보는 사람 - 설비 담당자 = 이상치·위험 영역 (boxplot·산점도)
#             경영진     = 큰 그림·라인별 비교 (barplot·countplot)
# 문장으로 - 사실 → 의미 → 행동. 그래프만 있으면 반쪽 리포트입니다.
# 단정 금지 - 그래프가 실제로 보여 준 것만 적습니다.
#   X "온도가 제어출력의 원인이다"   O "온도가 높을수록 제어출력이 낮은 경향(-0.74)"
#   X "이 줄은 고장이다"             O "이 줄의 제어출력이 정상 범위 밖"
#   X "저온은 반드시 이상을 만든다"  O "저온 영역에 이상이 몰림"
print("=" * 60)
print("[22] 사실 → 의미 → 행동 (숫자는 위에서 잰 것)")
# lo = [10-1] 에서 구한 수염 아래 한계, bad = [16] 의 이상 줄. 위에서 만든 변수를 다시 씀.
n_low = int((df["제어출력"] < lo).sum())
print(f"    사실: 제어출력 이상치 {n_low}개, 이상 판정 {len(bad)}건은 전부 온도 양 끝")
print("    의미: 일부 시점에 출력을 한계까지 써도 온도를 못 맞춤")
print("    행동: 저온 구간(855도 미만) 시점의 작업 기록 우선 확인")


# ====================================
# 실습 4·5·6 (18_02) - 종합 리포트
# ====================================
# (풀이 요령) subplots 로 칸을 만들고, 함수마다 ax=axes[번호] 로 칸을 지정. 마지막에 tight_layout.
# [문제 4] 1x3 칸에 라인별 개수 · 온도 분포 · 제어출력 박스플롯
fig, axes = plt.subplots(1, 3, figsize=(15, 4))
sns.countplot(data=df, x="라인", order=lines, hue="라인", palette="Set2", legend=False, ax=axes[0])
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[1])
sns.boxplot(data=df, y="제어출력", ax=axes[2])
axes[0].set_title("라인별 개수")
axes[1].set_title("소입로온도 분포")
axes[2].set_title("제어출력 박스플롯")
plt.tight_layout()
plt.show()
plt.close()

# [문제 5] 1x2 칸에 판정별 산점도 · 상관 heatmap
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", hue_order=verdicts, ax=axes[0])
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[1])
axes[0].set_title("판정별 소입로온도-제어출력")
axes[1].set_title("센서 상관관계")
plt.tight_layout()
plt.show()
plt.close()

# [문제 6] 2x2 리포트를 만들어 저장 (savefig 를 show 보다 먼저)
# 2x2 이면 axes 도 2x2. axes[0][0] 왼쪽 위, axes[0][1] 오른쪽 위, axes[1][0] 왼쪽 아래 …
print("=" * 60)
print("[실습 6] 2x2 리포트 저장")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[0][0])
sns.boxplot(data=df, x="라인", y="제어출력", order=lines, ax=axes[0][1])
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", hue_order=verdicts, ax=axes[1][0])
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[1][1])
axes[0][0].set_title("소입로온도 분포 - 정상 범위 확인")
axes[0][1].set_title("라인별 제어출력 - 이상치 위치")
axes[1][0].set_title("판정별 온도-출력 - 위험 영역")
axes[1][1].set_title("센서 상관관계")
fig.suptitle("열처리 공정 시각화 리포트 - 297줄 · 이상 12건")
plt.tight_layout()
# 저장 경로는 위에서 만든 OUT 폴더. savefig(파일) -> show 순서를 지킨 모범 답안.
fname = os.path.join(OUT, "05_시각화_리포트.png")
plt.savefig(fname, dpi=150, bbox_inches="tight")
print("    저장:", OUT_SHOW + "/05_시각화_리포트.png", "/ 파일이 생겼나:", os.path.exists(fname))
plt.show()
plt.close()


# =====================================================================
# 마무리 - 오늘 세운 것
# =====================================================================
# (선생님 한마디) 오늘 그림은 전부 'data=df, x=, y=, hue=' 네 자리의 조합. 이 네 자리만 기억하면 됨.
# 오늘 외울 문장 하나 - "sns 로 본체, plt 로 마무리, show 로 마침표"
#
# 오늘 배운 것을 한 줄씩
#   준비     sns.set_theme() 먼저 → 한글 글꼴 나중
#   분포     histplot(x=숫자, bins=, kde=, hue=)  · boxplot(y=숫자)
#   범주     boxplot(x=범주, y=숫자, hue=) · countplot(x=범주) · barplot(x=범주, y=숫자)
#   색       palette 는 hue 와 같이. 색만 바꿀 땐 hue=x 와 같은 열 + legend=False
#   관계     scatterplot(x, y, hue, alpha) · df.corr(numeric_only=True) · heatmap(corr, annot, fmt, cmap, center)
#   리포트   plt.subplots(행, 열) + ax= · set_title · tight_layout · savefig → show
#
# 오늘 밟은 함정 - 전부 오류 없이 지나가는 것들
#   ① set_theme 이 글꼴을 되돌린다 - 한글이 네모                    ([1]·[2])
#   ② hue 로 285줄과 12줄을 겹치면 작은 쪽이 안 보인다              ([8])
#   ③ "라인별 세정기" 를 countplot 으로 그리면 값은 무시하고 개수만    ([13])
#   ④ heatmap 에 center=0 을 빼면 관계 없는 칸도 색이 진해 보인다     ([18])
#   ⑤ show 뒤에 savefig 하면 빈 파일                                ([21])
#   ⑥ 상관은 원인이 아니다 - 리포트에 단정하지 않는다                ([17]·[22])
