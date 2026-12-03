# =====================================================================
#  10단원 기초문제 - 시각화 리포트   (정답 파일)
# =====================================================================
#  이 파일에서 연습하는 것
#    1. plt.boxplot 으로 상자 그림 그리기 (한 개, 두 개 나란히)
#    2. plt.subplots(1, 2) 로 한 장에 그래프 두 칸 만들기 · suptitle 로 큰 제목
#    3. corr 표를 plt.imshow 로 색깔 표(히트맵)로 그리기
#    4. seaborn 으로 같은 그림을 한 줄로 그리기
#
#  푸는 법: "# 여기에 코드" 자리에 코드를 쓰고 실행해서 [예상 결과]와 비교하세요.
#           그래프 문제는 창이 뜨면 [예상 결과]의 설명과 같은지 눈으로 봅니다.
#           창을 닫아야 다음 문제로 넘어갑니다. 정답은 정답 폴더에 있습니다.
# =====================================================================
import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (01단원과 같은 함수)
    실습/기초문제 에서 실행하면 ../../data, 정답 폴더에서 실행하면 ../../../data 를 찾습니다."""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
        os.path.join(here, "..", "..", "data", name),
        os.path.join(here, "..", "..", "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


# 한글 글꼴 설정 (윈도우: 맑은 고딕). 한 번만 해 두면 됩니다.
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False  # 음수 빼기 기호가 깨지지 않게

# ── 문제에서 쓰는 작은 표 (그대로 두세요) ──────────────────────────
# 두 반 학생 10명의 키(cm)와 몸무게(kg)입니다.
kids = pd.DataFrame(
    {
        "반": ["1반", "1반", "1반", "1반", "1반", "2반", "2반", "2반", "2반", "2반"],
        "키": [128, 135, 131, 140, 126, 138, 145, 142, 150, 136],
        "몸무게": [27, 31, 29, 35, 26, 33, 40, 37, 44, 32],
    }
)


# ---------------------------------------------------------------------
# [문제 1] kids 의 키로 상자 그림(boxplot)을 그리고 제목 "키 상자 그림" 을 다세요.
print("\n[문제 1]")
plt.boxplot(kids["키"])
plt.title("키 상자 그림")
plt.show()
# [예상 결과]
#   ※ 그래프 창: 상자 하나. 상자 가운데 선(중앙값)이 약 137, 위아래 수염이 126~150.
# [힌트] plt.boxplot(값들)

# ---------------------------------------------------------------------
# [문제 2] 1반 키와 2반 키를 골라 one, two 에 담고, 상자 그림 두 개를 나란히 그리세요.
#          가로축 글자는 "1반", "2반" 으로 다세요.
print("\n[문제 2]")
one = kids[kids["반"] == "1반"]["키"]
two = kids[kids["반"] == "2반"]["키"]
plt.boxplot([one, two])
plt.xticks([1, 2], ["1반", "2반"])
plt.show()
# [예상 결과]
#   ※ 그래프 창: 상자 두 개. 오른쪽(2반) 상자가 왼쪽(1반)보다 위에 있습니다.
# [힌트] plt.boxplot([묶음1, 묶음2]) - 상자 자리는 1, 2 번이라 xticks([1, 2], [글자들])

# ---------------------------------------------------------------------
# [문제 3] plt.subplots(1, 2) 로 칸 두 개를 만들어
#          왼쪽 칸에 키 히스토그램, 오른쪽 칸에 키 상자 그림을 그리세요.
print("\n[문제 3]")
fig, axes = plt.subplots(1, 2)
axes[0].hist(kids["키"])
axes[1].boxplot(kids["키"])
plt.show()
# [예상 결과]
#   ※ 그래프 창 하나에 그림 두 칸: 왼쪽은 막대(히스토그램), 오른쪽은 상자 그림.
# [힌트] fig, axes = plt.subplots(1, 2) 다음 axes[0].hist(...) · axes[1].boxplot(...)

# ---------------------------------------------------------------------
# [문제 4] 문제 3 그림에 칸 제목("분포", "상자 그림")과 큰 제목 "우리 반 키 리포트" 를 다세요.
print("\n[문제 4]")
fig, axes = plt.subplots(1, 2)
axes[0].hist(kids["키"])
axes[0].set_title("분포")
axes[1].boxplot(kids["키"])
axes[1].set_title("상자 그림")
fig.suptitle("우리 반 키 리포트")
plt.tight_layout()
plt.show()
# [예상 결과]
#   ※ 그래프 창: 문제 3 그림 + 칸마다 작은 제목 + 맨 위에 큰 제목 하나.
# [힌트] 칸 제목은 axes[0].set_title(...), 큰 제목은 fig.suptitle(...), 겹침 방지는 plt.tight_layout()

# ---------------------------------------------------------------------
# [문제 5] 키와 몸무게의 상관계수 표를 corr 에 담고 소수 둘째 자리까지 출력하세요.
print("\n[문제 5]")
corr = kids[["키", "몸무게"]].corr().round(2)
print(corr)
# [예상 결과]
#           키   몸무게
#   키    1.00  0.99
#   몸무게  0.99  1.00
# [힌트] kids[["키", "몸무게"]].corr() - 06단원의 corr 를 표 전체에 씁니다.

# ---------------------------------------------------------------------
# [문제 6] corr 표를 색깔 표(히트맵)로 그리고 옆에 색 막대(colorbar)를 다세요.
#          색 범위는 -1 ~ 1 로 고정하고(vmin=-1, vmax=1), 색은 cmap="coolwarm" 을 씁니다.
print("\n[문제 6]")
plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
plt.colorbar()
plt.xticks([0, 1], corr.columns)
plt.yticks([0, 1], corr.columns)
plt.show()
# [예상 결과]
#   ※ 그래프 창: 2 x 2 칸이 모두 진한 빨강입니다(상관이 1 에 가까워서). 오른쪽에 -1~1 색 막대.
# [힌트] plt.imshow(표, cmap="coolwarm", vmin=-1, vmax=1) · plt.colorbar() · 칸 이름은 xticks/yticks([0, 1], corr.columns)

# ---------------------------------------------------------------------
# [문제 7] seaborn 으로 반별 키 상자 그림을 한 줄로 그리세요.
print("\n[문제 7]")
sns.boxplot(data=kids, x="반", y="키")
plt.show()
# [예상 결과]
#   ※ 그래프 창: 문제 2 와 같은 상자 두 개. 축 이름(반, 키)이 저절로 붙습니다.
# [힌트] sns.boxplot(data=표, x="나눌 열", y="잴 열")

# ---------------------------------------------------------------------
# [문제 8] (실제 데이터) data 폴더의 18_열처리.csv 를 읽어 line 에 담고,
#          라인별 줄 수를 출력한 뒤, 라인별 소입로온도 상자 그림을 seaborn 으로 그리세요.
print("\n[문제 8]")
line = pd.read_csv(dp("18_열처리.csv"), encoding="utf-8-sig")
print(line["라인"].value_counts())
sns.boxplot(data=line, x="라인", y="소입로온도")
plt.show()
# [예상 결과]
#   라인
#   주간    100
#   야간     99
#   특근     98
#   Name: count, dtype: int64
#   ※ 그래프 창: 주간·야간·특근 상자 3개. 상자 밖에 점(멀리 있는 값)이 여러 개 찍혀 있습니다.
# [힌트] 문제 7 과 같은 줄에 data=line, x="라인", y="소입로온도" 를 넣습니다.
