# =============================================
# 06 단원. 종합 실습 - 열고, 살피고, 닦고, 재고, 그리고, 적는다  (교재 19단원)
# =============================================
# 오늘은 새 문법이 없습니다. 따로 배운 도구를 정해진 순서로 이어 붙이는 날입니다.
# 함수 이름은 잊어도 됩니다. "흐름의 큰 그림" 을 손에 익히는 게 목표예요.
#
# 오늘 만들 결과물 두 개
#   1) 정제 데이터셋 - 결측 0, 중복 0, 이상치 판단 완료. 분석의 토대가 되는 깨끗한 표
#   2) 분석 리포트   - 개요 · 전처리 · 발견 · 결론 4단 문서. 동료가 읽고 행동할 수 있는 글
# 이 두 개를 데이터 두 개에 차례로 적용합니다.
#   1부 data/19_열처리_공정.csv - 교재의 "SECOM 샘플" 자리. 302행 22열, 센서 20개 + 판정
#   2부 data/19_ai4i_샘플.csv  - 교재의 "AI4I 샘플". 밀링머신 800행 8열
#
# ※ 교재는 secom_샘플.csv 라는 이름을 씁니다. 우리 data 폴더에는 같은 모양의
#   19_열처리_공정.csv 가 있어서 이걸 씁니다. 그래서 교재의 예상 결과와 숫자가
#   조금씩 다른 곳이 있습니다(예: 판정 분포). 주석의 숫자는 이 파일로 실제 돌린 값입니다.
#
# 실행하면 outputs/06_제조데이터_종합실습/ 아래에 파일 네 개가 생깁니다.
#   1부_정제완료.csv · 1부_상관_heatmap.png · 2부_정제완료.csv · 리포트_비교.csv

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import font_manager


def dp(name):
    """
    실행 위치가 어디든 data 폴더를 찾아주는 작은 도우미 함수

    "data/19_열처리_공정.csv" 는 지금 있는 폴더 아래의 data를 뜻함.
    그래서 터미널이 어느 폴더에 서있느냐에 따라 같은 코드가 되기도 하고
    FileNotFoundError가 되기도 한다.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


SECOM = dp("19_열처리_공정.csv")  # 1부 - 지저분한 쪽 (교재의 SECOM 샘플)
AI4I = dp("19_ai4i_샘플.csv")  # 2부 - 깨끗한 쪽

OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "06_제조데이터_종합실습"
)
OUT_SHOW = "outputs/06_제조데이터_종합실습"  # 화면에 찍을 짧은 이름
os.makedirs(OUT, exist_ok=True)  # 폴더가 이미 있어도 그냥 넘어가라

# 한글 글꼴 - 후보 중 이 컴퓨터에 있는 첫 글꼴을 씁니다.
# 윈도우는 Malgun Gothic, 맥은 AppleGothic. 없으면 글자가 □ 로 나옵니다.
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False  # 음수의 빼기 기호가 깨지는 것 방지
# ★ seaborn 은 matplotlib 위에서 그립니다. 그래서 글꼴 설정도 이걸로 같이 먹습니다.


# =============================================
# 0. 오늘의 큰 그림 - 7단계 워크플로우
# =============================================
# 상황) 처음 보는 csv 파일을 받았습니다. 어디서부터 손대야 할지 막막합니다.
# 그럴 때 꺼내 쓰는 순서표가 있습니다. 일곱 칸입니다.
#
# 워크플로우 = 일을 처리하는 정해진 순서. 요리 레시피의 "1. 재료 손질 2. 볶기" 같은 것
#
# 비유: 집 청소를 생각해 보세요. 바닥을 닦고 나서 먼지를 털면 바닥을 또 닦아야 합니다.
#   위에서 아래로, 털고 나서 닦는 순서가 있는 이유가 그겁니다.
#   분석도 같습니다. 앞 단계를 건너뛰면 뒤 단계가 망가집니다.
#   - 결측을 안 치우면 평균이 왜곡되거나 계산이 막힙니다 -> 그래서 통계보다 먼저
#   - 이상치를 두면 그래프 전체가 찌그러져 봐야 할 패턴이 가려집니다
#
# 다만 한 방향으로만 흐르는 건 아닙니다. 통계를 내다가 이상하면 전처리로 돌아갑니다.
# 그리고 전처리(결측·이상치)가 전체 시간의 절반 이상입니다. "데이터 분석의 80% 는 청소"
# 지루하다고 느끼지 말고, 이게 분석가가 실제로 하는 일의 핵심이라고 받아들이세요.

print("=" * 60)
print("[0] 분석 워크플로우 7단계")
steps = [
    ("불러오기", "pd.read_csv()", "데이터를 내 손 안으로"),
    ("구조 파악", "shape · info()", "무엇으로 이루어졌는지 지도 그리기"),
    ("결측치 처리", "fillna · drop", "빈 자리를 메워 계산 막힘 방지"),
    ("이상치·중복", "IQR · duplicated", "데이터를 왜곡하는 값 솎아내기"),
    ("통계·상관", "describe · corr", "패턴을 숫자로 끌어내기"),
    ("시각화", "histplot · heatmap", "숫자를 눈으로 볼 수 있게"),
    ("리포트", "개요·전처리·발견·결론", "남이 이해할 언어로 정리"),
]
for i, (name, tool, why) in enumerate(steps, start=1):
    print(f"    STEP {i}  {name:<7} {tool:<22} {why}")
print("    한 줄로: 열고, 살피고, 닦고, 재고, 그리고, 적는다")


# =============================================
# 1. 첫 점검 다섯 가지 - 지도부터 봅니다 (실습 1)
# =============================================
# 상황) 처음 가는 길을 운전하기 전에 지도부터 봅니다. 데이터도 생김새부터 봅니다.
# 어떤 데이터를 받아도 첫 5분 동안 거의 기계적으로 하는 다섯 가지 -
#
#   점검     확인 방법                 무엇을 보나
#   크기     df.shape                  몇 행 몇 열인가
#   자료형   df.info()                 숫자인지 글자인지 (글자로 들어와 있으면 계산이 막힘)
#   결측     df.isna().sum()           빈 칸이 어디에 얼마나
#   이상치   df.describe()             최솟값·최댓값에 말이 안 되는 값이 있나
#   중복     df.duplicated().sum()     똑같은 줄이 있나 (있으면 그만큼 통계가 왜곡)
#
# 데이터 배경도 먼저 압니다. 교재의 SECOM 은 반도체 공장 센서 데이터입니다.
#   한 행 = 제품 하나가 라인을 지나며 측정된 기록
#   한 열 = 센서 하나의 값 (그래서 열이 많음)
#   마지막 열 판정 = 통과 -1 / 불량 1   <- 0·1 이 아니라 -1·1 입니다
# 우리 파일도 같은 모양입니다. 센서 이름이 번호뿐이라 무슨 센서인지는 모릅니다.

print("=" * 60)
print("[1] 실습 1 - 불러오기와 구조 진단")
df = pd.read_csv(SECOM, encoding="utf-8-sig")  # 맨 앞 BOM 을 떼고 읽습니다
print("    shape:", df.shape)
print("    앞 3줄 (앞 5열만):")
print(df.iloc[:3, :5])

print()
print("[1-1] 자료형 - info()")
df.info()
# info() 는 print 없이 스스로 찍습니다. print(df.info()) 로 쓰면 끝에 None 이 하나 더 붙어요.
# 측정시각은 글자(str), 판정은 정수, sensor_01~20 은 소수입니다.
# Non-Null Count 가 302 보다 작은 열 = 빈 칸이 있는 열

print()
print("[1-2] 판정 분포 - 통과(-1) 와 불량(1)")
print(df["판정"].value_counts())
print("    불량 비율: %.1f %%" % ((df["판정"] == 1).mean() * 100))
# 교재 예상 결과는 285 / 17 인데, 우리 파일은 282 / 20 입니다. 파일이 달라서 그렇습니다.
#
# 불균형 데이터 = 한쪽 그룹이 다른 쪽보다 훨씬 적은 데이터.
#   잘 관리되는 공장은 대부분 정상이라 자연스럽게 이렇게 됩니다.
#   ★ 불량 그룹은 표본이 적어서 우연에 크게 흔들립니다. 평균을 비교할 때 각별히 조심.
#
# 결측과 이상치도 배경을 알고 봅니다.
#   결측 = 난수가 아니라 센서가 고장 났거나 측정을 놓친 시점
#   이상치 = 센서 오작동일 수도, 실제 공정 문제의 신호일 수도. 어느 쪽이냐에 따라 처리가 정반대

print()
print("[1-3] 남은 두 점검 - 결측 총합과 중복")
print("    결측 총합   :", df.isna().sum().sum(), "칸")
print("    중복된 줄 수:", df.duplicated().sum(), "줄")


# =============================================
# 2. 요약 통계로 품질 진단 - 결측 많은 열 찾기 (실습 2)
# =============================================
# describe() 한 줄이면 숫자 열의 개수·평균·표준편차·최소·사분위수·최대가 다 나옵니다.
# 여기서 count 줄이 단서입니다. 302 보다 작으면 그만큼 비어 있다는 뜻이에요.
#
# 비유: 출석부에서 결석자를 찾는 것과 같습니다. 정원이 302명인데 출석이 180명이면
#   122명이 빠진 반입니다. 그 반은 "평균 점수" 를 믿기 어렵습니다.

print("=" * 60)
print("[2] 실습 2 - describe 로 훑기 (앞 5개 센서)")
desc = df.describe()
print(desc.iloc[:, :5].round(2))

print()
print("[2-1] count 줄만 - 302 보다 작으면 결측")
cnt = desc.loc["count"]
print(cnt[cnt < len(df)].astype(int).to_dict())

print()
print("[2-2] 결측 비율(%) 높은 순")
ratio = (df.isna().sum() / len(df) * 100).round(1)
print(ratio.sort_values(ascending=False).head(6))
# 결측 비율 = 빈 칸 개수 / 전체 줄 수 x 100
# 개수보다 비율로 봐야 합니다. 302줄 중 30칸과 3000줄 중 30칸은 무게가 다릅니다.


# =============================================
# 3. 결측 - 제거할까 채울까 (실습 3)
# =============================================
# 길은 두 개입니다.
#   OPTION A 제거 - 빈 칸이 너무 많은 열은 통째로 뺍니다. 정보가 거의 없으니까.
#                   df.drop(columns=...)
#   OPTION B 대체 - 일부만 빈 열은 적절한 값으로 메웁니다. 데이터를 살리는 길.
#                   df.fillna(df.median())
#
# 판단 흐름
#   STEP 1 열별 결측 비율 계산 -> STEP 2 기준선 30% 와 비교
#   -> 30% 초과면 제거 / 30% 이하면 중앙값으로 채우기
#
# 왜 평균이 아니라 중앙값인가?
#   중앙값 = 값을 줄 세웠을 때 가운데 값. 끝에 튄 값 하나에 안 흔들립니다.
#   비유: 다섯 명 월급 200·210·220·230 만원에 회장님 10억이 섞이면 평균은 2억이 넘습니다.
#        중앙값은 220 그대로예요. 빈 칸을 "보통 값" 으로 채우려면 중앙값이 안전합니다.
#
# ★ 30% 는 절대 법칙이 아니라 처음 배울 때의 기준점입니다. 데이터와 상황에 따라 바꿉니다.

print("=" * 60)
print("[3] 실습 3 - 30% 초과 열은 제거, 나머지는 중앙값으로")
drop_cols = ratio[ratio > 30].index.tolist()
print("    제거할 열:", drop_cols)
df_clean = df.drop(columns=drop_cols)
df_clean = df_clean.fillna(df_clean.median(numeric_only=True))
# numeric_only=True = 숫자 열만 중앙값을 내라.
#   측정시각은 글자라서 중앙값이 없습니다. 이걸 빼먹으면 TypeError 가 납니다.

print()
print("[3-1] 검증 - 결측이 0 인가, 열이 줄었나")
print("    남은 결측:", df_clean.isna().sum().sum())
print("    열 수    :", df.shape[1], "->", df_clean.shape[1])

print()
print("[3-2] 중앙값으로 채우면 무엇이 변하나 - sensor_11 (결측 25.5%)")
before = df["sensor_11"]
after = df_clean["sensor_11"]
print("    채우기 전 중앙값 %.2f / 표준편차 %.2f" % (before.median(), before.std()))
print("    채운 뒤   중앙값 %.2f / 표준편차 %.2f" % (after.median(), after.std()))
# 중앙값은 그대로인데 표준편차가 줄었습니다. 같은 값 77개를 가운데에 끼워 넣었으니까요.
# 채우기는 공짜가 아닙니다. "흩어짐이 실제보다 작아 보인다" 를 리포트에 적어 둡니다.


# =============================================
# 4. 이상치 - 오류인가 신호인가 (실습 4 앞부분)
# =============================================
# 이상치를 발견하면 바로 지우지 말고 먼저 판단합니다.
#
#   구분   측정 오류            진짜 신호
#   원인   센서 오작동           설비 이상
#   처리   제거·보정             보존·주목
#   예시   접촉 불량 스파이크     고장 전 진동 급증
#
# 판단 없이 지우면 "고장 직전 진동 급증" 같은 결정적 신호도 같이 사라집니다.
# 예지보전에서는 이상치가 곧 고장 신호인 경우가 많습니다. 다른 분야보다 더 신중하게.
#
# IQR = Q3 - Q1. 가운데 50% 가 퍼진 폭입니다.
#   Q1(1사분위) = 줄 세웠을 때 아래에서 25% 지점, Q3 = 75% 지점
#   정상 범위 = Q1 - 1.5 x IQR  ~  Q3 + 1.5 x IQR. 이걸 벗어나면 이상치 후보
#   비유: 반 키를 줄 세우고 가운데 절반이 서 있는 폭을 잰 뒤, 그 폭의 1.5배보다
#        더 멀리 떨어진 사람을 "눈에 띄는 사람" 으로 부르는 것.
#   평균·표준편차를 안 쓰니, 튄 값이 기준선을 끌고 가지 못합니다 (03단원 10·11번).

print("=" * 60)
print("[4] 실습 4 - sensor_03 의 IQR 이상치 (교재와 같은 센서)")
v = df_clean["sensor_03"]
Q1, Q3 = v.quantile(0.25), v.quantile(0.75)
IQR = Q3 - Q1
low, high = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
print("    Q1 %.1f / Q3 %.1f / IQR %.1f" % (Q1, Q3, IQR))
print("    정상 범위: %.1f ~ %.1f" % (low, high))
print("    이상치 개수:", int(((v < low) | (v > high)).sum()))
# 우리 파일의 sensor_03 은 이상치가 0개입니다 (교재 파일은 6개).
# 0개도 답입니다. "이 센서는 튀는 값 없이 고르다" 는 정보예요. 다른 센서도 봅니다.


def iqr_flags(s, k=1.5):
    """
    위 네 줄의 IQR 계산을 함수로 묶은 것. 같은 일을 여러 번 하면 함수로 만듭니다.
    정상 범위 밖이면 True 인 열과 (low, high) 를 돌려줍니다.
    """
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    lo, hi = q1 - k * (q3 - q1), q3 + k * (q3 - q1)
    return (s < lo) | (s > hi), (lo, hi)


print()
print("[4-1] 센서 전체를 IQR 로 훑기 - 이상치 개수 / 그중 불량(1) 줄")
sensor_cols = [c for c in df_clean.columns if c.startswith("sensor")]
for c in sensor_cols:
    m = iqr_flags(df_clean[c])[0]
    n_hit = int((m & (df_clean["판정"] == 1)).sum())
    print(f"    {c}  이상치 {int(m.sum()):>3}개 / 불량 {n_hit:>2}줄")

print()
print("[4-2] 오류인가 신호인가 - sensor_09 를 판정과 겹쳐 보기")
out_mask, (low9, high9) = iqr_flags(df_clean["sensor_09"])
print("    정상 범위: %.2f ~ %.2f / 이상치 %d개" % (low9, high9, out_mask.sum()))
print(pd.crosstab(out_mask, df_clean["판정"], rownames=["이상치"]))
# crosstab = 두 열의 값 조합별로 몇 줄인지 세어 주는 표 (교재 14단원)
# 이상치 줄에 불량(1)이 몰려 있으면 "신호" 쪽, 고르게 흩어져 있으면 "오류" 쪽을 의심합니다.
# sensor_09 는 불량 20줄이 전부 이상치 안에 들어 있습니다 -> 지우면 불량 신호가 통째로 사라집니다.
# 그래서 여기서는 지우지 않고 표시만 해 둡니다.
df_clean["sensor_09_이상"] = out_mask.astype(int)  # 1 = 이상치 후보. 지우지 않고 표시


# =============================================
# 5. 중복 제거와 정제본 저장 (실습 4 뒷부분) - 결과물 1
# =============================================
# 중복 = 모든 칸이 똑같은 줄. 같은 기록이 두 번 들어간 것.
# 두 번 세면 그 줄의 무게가 두 배가 됩니다. 그래서 하나만 남깁니다.
#
# 정제를 마친 표는 파일로 남깁니다. 다음 단계는 이 파일에서 시작합니다.
#   index=False      = 0,1,2... 줄 번호를 따로 저장하지 마라
#   encoding="utf-8-sig" = 엑셀로 열어도 한글이 안 깨지게

print("=" * 60)
print("[5] 중복 제거 후 저장")
print("    중복 줄 위치:", df_clean.index[df_clean.duplicated(keep=False)].tolist())
# keep=False = 짝꿍까지 전부 True 로 표시. 기본값(keep="first")은 두 번째부터만 표시합니다.
df_final = df_clean.drop_duplicates()
print("    줄 수:", len(df_clean), "->", len(df_final))

clean_path = os.path.join(OUT, "1부_정제완료.csv")
df_final.to_csv(clean_path, index=False, encoding="utf-8-sig")
print("    저장:", OUT_SHOW + "/1부_정제완료.csv", df_final.shape)
print("    결측", df_final.isna().sum().sum(), "/ 중복", df_final.duplicated().sum())


# =============================================
# 6. 기초·그룹 통계 - 숫자로 성격 읽기 (실습 5)
# =============================================
# 통계는 어려운 수학이 아니라 데이터 성격을 읽는 도구입니다.
#   평균·중앙값·표준편차로 분포의 모양을 봅니다.
#   평균 ≈ 중앙값 -> 고르게 퍼진 분포 / 크게 다르면 한쪽으로 치우친 분포
#   표준편차 = 값들이 평균에서 평균적으로 얼마나 떨어져 있나. 크면 흩어짐.
#
# 그룹 통계 = 판정처럼 그룹 기준이 있으면 나눠서 잽니다. "나누고, 재고, 비교한다"

print("=" * 60)
print("[6] 실습 5 - 정제본을 다시 불러와서 시작")
df = pd.read_csv(clean_path, encoding="utf-8-sig")
# ★ 저장한 파일에서 다시 시작하는 게 실무 습관입니다. 앞 단계를 다시 안 돌려도 됩니다.
print("    shape:", df.shape)

s5 = df["sensor_05"]
print()
print("[6-1] sensor_05 의 대표 통계량")
print("    평균 %.2f / 중앙값 %.2f / 표준편차 %.2f" % (s5.mean(), s5.median(), s5.std()))
print("    평균 - 중앙값 = %.2f" % (s5.mean() - s5.median()))
# 평균과 중앙값이 거의 같습니다(-0.01) -> 한쪽으로 치우치지 않은 고른 분포입니다.
# 둘이 크게 다르면 한쪽으로 튄 값들이 평균을 끌고 간 것입니다 (02단원 12-2 의 토크처럼).
# ★ pandas 의 std() 는 분모가 n-1 (ddof=1) 입니다. NumPy 의 std() 와 다릅니다 (02단원 12-3).

print()
print("[6-2] 판정별 그룹 통계 - sensor_01")
print(df.groupby("판정")["sensor_01"].agg(["count", "mean", "std"]).round(2))
# groupby("판정") = 판정 값이 같은 줄끼리 묶기 / agg([...]) = 묶음마다 여러 통계를 한 번에
# 불량 그룹 평균이 8 정도 높지만 표준편차도 35.65 로 큽니다. 불량은 20줄뿐이라
# ★ 평균 차이가 커 보여도 우연일 수 있다는 걸 기억하세요.


# =============================================
# 7. 상관 분석 - 함께 움직이는가 (실습 6)
# =============================================
# 상관계수 = 두 값이 얼마나 같이 움직이는지 -1 ~ 1 사이 숫자로 나타낸 것.
#   1 에 가까우면 같이 오르고, -1 이면 반대로, 0 이면 상관없이 움직입니다.
#   부호보다 크기가 중요할 때는 절댓값(abs)으로 줄 세웁니다.
#
# ★ 상관은 인과가 아니다.
#   비유: 아이스크림 판매와 물놀이 사고는 함께 늘어납니다. 그런데 아이스크림이
#        사고의 원인은 아니에요. "여름" 이라는 숨은 요인이 둘 다 끌어올린 것입니다.
#   강한 상관은 흥미로운 단서일 뿐. 원인은 추가 실험·도메인 지식으로 따로 확인합니다.

print("=" * 60)
print("[7] 실습 6 - 판정과 상관이 큰 센서")
num_cols = [c for c in df.select_dtypes(include=np.number).columns if c != "sensor_09_이상"]
# select_dtypes(include=np.number) = 숫자 열만 고르기. 측정시각(글자)이 빠집니다.
# 4-2 에서 만든 표시 열(sensor_09_이상)은 측정값이 아니라서 뺍니다.
corr = df[num_cols].corr()
print("    상관행렬 크기:", corr.shape)
top = corr["판정"].abs().sort_values(ascending=False)
print(top.head(5).round(3))
print("    ★ 1위 판정 자신(1.0)은 빼고 읽습니다. 자기 자신과는 늘 1 입니다.")
best = top.index[1]  # 판정 다음, 가장 관련이 큰 센서
print("    판정과 가장 관련 큰 센서:", best, "/ 상관계수(부호 포함) %.3f" % corr.loc[best, "판정"])
print(df.groupby("판정")[best].mean().round(2).to_dict(), "<- 판정별 평균")


# =============================================
# 8. 목적별 차트 선택과 시각화 (실습 7)
# =============================================
# 시각화에서 가장 중요한 건 예쁜 그래프가 아니라 맞는 그래프입니다.
# 보고 싶은 것이 정해지면 차트도 정해집니다. 이 표를 외워 두세요.
#
#   보고 싶은 것   차트          함수
#   값의 분포      히스토그램    sns.histplot
#   이상치 범위    박스플롯      sns.boxplot
#   두 값 관계     산점도        sns.scatterplot
#   여러 상관      히트맵        sns.heatmap
#
# 잘못 고르면 패턴을 오히려 가립니다. 분포를 봐야 하는데 산점도를 그리면 헷갈려요.
#
# 그래프 창이 뜨면 창을 닫아야 다음 줄로 넘어갑니다. 실행이 멈춘 것 같으면 열린 창부터 보세요.
# 저장할 그림은 savefig 를 show 보다 먼저 씁니다. 창을 닫고 나면 빈 그림이 저장됩니다.

print("=" * 60)
print("[8] 실습 7 - 분포 · 이상치 · 상관을 그림으로")

# 8-1 분포 - 막대가 어디에 몰려 있나
plt.figure(figsize=(7, 4))
sns.histplot(df["sensor_09"], bins=30)
plt.title("sensor_09 분포")
plt.tight_layout()
plt.show()
plt.close()

# ※ 교재는 sensor_03 을 그립니다. 우리 파일의 sensor_03 은 이상치가 0개라
#   4-2 에서 이상치·불량이 겹친 sensor_09 를 그립니다. 코드는 열 이름만 다릅니다.

# 8-2 이상치 - 상자 밖의 점이 4-2 에서 센 이상치입니다
# 박스플롯 = 상자가 Q1~Q3(가운데 50%), 수염이 1.5 x IQR 까지, 그 밖의 점이 이상치 후보
plt.figure(figsize=(7, 3))
sns.boxplot(x=df["sensor_09"])
plt.title("sensor_09 이상치")
plt.tight_layout()
plt.show()
plt.close()

# 8-3 상관 - 색이 진할수록 강한 상관. 빨강은 같이 오름, 파랑은 반대로
plt.figure(figsize=(10, 8))
sns.heatmap(df[num_cols].corr(), cmap="coolwarm", center=0)
# center=0 = 상관 0 을 흰색 가운데로 둡니다. 그래야 +와 -가 색으로 갈립니다.
plt.title("센서 상관 heatmap")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "1부_상관_heatmap.png"), dpi=120)  # show 보다 먼저
plt.show()
plt.close()
print("    그림 3장 (분포 · 박스플롯 · heatmap)")
print("    저장:", OUT_SHOW + "/1부_상관_heatmap.png")


# =============================================
# 9. 분석 리포트 4단 구조 - 결과물 2 (SECOM)
# =============================================
# 좋은 리포트는 정해진 구조가 있습니다.
#   1. 개요     데이터 크기와 분석 목적
#   2. 전처리   무엇을 얼마나 왜 처리했는지 - 근거가 가장 중요
#   3. 발견     통계·시각화로 찾은 사실 - 구체적 숫자로 (sensor_09 처럼 이름과 값)
#   4. 결론     좋은 결론 = 데이터 사실 + 다음 행동
#
#   사실만 나열   "sensor_09 가 불량과 상관이 높음"       -> 그냥 보고서
#   사실 + 행동   "sensor_09 를 우선 점검 대상으로 지정"   -> 의사결정을 돕는 제안
#   우리 목표는 후자입니다.
#
# 리포트 문장은 손으로 숫자를 적지 않고 변수로 채웁니다.
# 데이터가 바뀌면 숫자도 따라 바뀌어서 옮겨 적다 틀릴 일이 없습니다.

print("=" * 60)
print("[9] SECOM 분석 리포트")
n_bad = int((df["판정"] == 1).sum())
report1 = {
    "1. 개요": f"반도체 공정형 센서 데이터 {len(df)}행 · 원본 22열. 목적: 불량(판정 1)과 관련 큰 센서 찾기",
    "2. 전처리": f"결측 30% 초과 {len(drop_cols)}개 열 제거({', '.join(drop_cols)}) -> "
    f"나머지 중앙값 대체 -> 중복 {len(df_clean) - len(df_final)}줄 제거. "
    f"sensor_09 IQR 이상치 {int(out_mask.sum())}개는 불량과 겹쳐 신호로 보고 보존",
    "3. 발견": f"판정과 상관 절댓값 1위 {best}({corr.loc[best, '판정']:.3f}). "
    f"불량은 {n_bad}줄({n_bad / len(df):.1%})뿐이라 그룹 평균은 우연에 흔들릴 수 있음",
    "4. 결론": f"{best} 를 우선 점검 대상으로 지정해 다음 달 정비 우선순위에 반영. "
    f"이상치·불량이 함께 나타난 센서는 일일 모니터링",
}
for k, txt in report1.items():
    print("   ", k)
    print("       ", txt)
# 다 쓰고 나면 한 번 소리 내어 읽어 봅니다. 개요부터 결론까지 흐름이 자연스러운가.


# =============================================
# 10. 새 데이터에 같은 흐름 한 번 더 - AI4I (실습 8)
# =============================================
# 한 번은 우연일 수 있지만, 두 번 하면 흐름이 진짜 내 것이 됩니다.
#   - 분석의 뼈대(7단계)는 데이터가 바뀌어도 같습니다
#   - 데이터 성격에 따라 각 단계의 "비중" 만 달라집니다
#     결측이 많으면 전처리에 무게, 그룹이 분명하면 그룹 비교에 무게
#
# AI4I = 밀링머신(금속을 깎는 공작기계) 데이터
#   측정값   공기온도·공정온도·회전속도·토크·공구마모
#   제품타입 L / M / H - 품질 등급. 범주형이라 그룹 기준이 됩니다
#   고장여부 정상 0 / 고장 1 -> 0과 1의 평균이 곧 고장 비율
#
# 범주형 = 숫자가 아니라 "종류" 를 나타내는 값. 더하거나 평균 낼 수 없습니다.
#
#   특성       SECOM            AI4I
#   설비       반도체 공정      밀링머신
#   컬럼 수    많음 (22개)      적음 (8개)
#   결측치     많음             거의 없음
#   그룹 기준  판정(통과/불량)  제품타입(L/M/H)

print("=" * 60)
print("[10] 실습 8 - AI4I 진단")
ai = pd.read_csv(AI4I, encoding="utf-8-sig")
print("    shape:", ai.shape, "/ 결측 총합:", ai.isna().sum().sum())
print("    열 이름:", ai.columns.tolist())
print("    제품타입 분포:", ai["제품타입"].value_counts().to_dict())
print("    고장여부 분포:", ai["고장여부"].value_counts().to_dict())

print()
print("[10-1] 제품타입별 고장 비율")
print(ai.groupby("제품타입")["고장여부"].mean().round(3))
# 고장여부가 0/1 이라 평균 = 1의 비율 = 고장률. 0.05 면 100대 중 5대 꼴

print()
print("[10-2] 고장여부와 상관이 큰 측정값")
nc = ai.select_dtypes(include=np.number).columns.drop("UID")
# UID 는 1~800 줄 번호라서 측정값이 아닙니다. 숫자라고 다 측정값은 아니에요.
ai_corr = ai[nc].corr()
print(ai_corr["고장여부"].abs().sort_values(ascending=False).round(3).head(4))


# =============================================
# 11. AI4I 전처리 - 가볍게: 이상치·중복·타입
# =============================================
# 결측이 없으니 전처리가 가볍습니다. IQR 과 중복 위주로 봅니다.
#   이상치 - 토크 같은 측정값에 SECOM 과 똑같은 IQR 코드를 씁니다
#   중복   - 똑같은 줄이 들어가 있나 duplicated 로 확인
#   타입   - 제품타입은 글자(str). 평균 계산에서 numeric_only 로 빠집니다
# 이상치를 찾으면 무조건 지우지 말고, 고장과 관련 있는지 한 번 따져 봅니다.


print("=" * 60)
print("[11] AI4I 전처리 - 이상치 · 중복 · 타입")
tq_flag, (tq_lo, tq_hi) = iqr_flags(ai["토크_Nm"])  # 4번에서 만든 함수를 그대로
print("    토크 정상 범위: %.1f ~ %.1f / 이상치 %d개" % (tq_lo, tq_hi, tq_flag.sum()))
print("    이상치 줄의 고장률: %.3f / 나머지: %.3f"
      % (ai.loc[tq_flag, "고장여부"].mean(), ai.loc[~tq_flag, "고장여부"].mean()))
# 토크 이상치 6줄에는 고장이 하나도 없습니다(0.000). SECOM 의 sensor_09 와 정반대예요.
# 그렇다고 바로 "오류" 라고 지우지는 않습니다. 6줄은 판단하기엔 적고, 값 자체가
# 말이 안 되는 숫자(음수 토크 같은)도 아닙니다. 지우지 않고 그대로 둡니다.

print()
print("    측정값별 IQR 이상치 개수:")
for c in ["공기온도_K", "공정온도_K", "회전속도_rpm", "토크_Nm", "공구마모_min"]:
    print(f"      {c:<12} {int(iqr_flags(ai[c])[0].sum()):>3}개")

print()
print("    중복 줄 수:", ai.duplicated().sum())
print("    제품타입 자료형:", ai["제품타입"].dtype)
try:
    ai.mean()  # 글자 열이 섞인 채로 평균을 내면
except TypeError as e:
    print("    ai.mean()               : TypeError -", str(e)[:50], "...")
print("    ai.mean(numeric_only=True): 숫자 열", len(ai.mean(numeric_only=True)), "개만 계산")

ai_clean = ai.drop_duplicates()
ai_clean.to_csv(os.path.join(OUT, "2부_정제완료.csv"), index=False, encoding="utf-8-sig")
print("    저장:", OUT_SHOW + "/2부_정제완료.csv", ai_clean.shape)


# =============================================
# 12. AI4I 제품타입별 그룹 비교
# =============================================
# SECOM 에서 판정으로 나눈 것과 똑같은 방식입니다. 기준 열만 제품타입으로 바뀝니다.
#   1) 타입별 측정값 평균 비교  2) 타입별 고장 비율
# "어떤 등급 제품이 더 자주 고장 나나" - 품질 관리에 바로 쓰이는 정보입니다.

print("=" * 60)
print("[12] 제품타입별 측정값 평균과 고장률")
grp = ai_clean.groupby("제품타입")[
    ["공정온도_K", "회전속도_rpm", "토크_Nm", "공구마모_min", "고장여부"]
].mean().round(3)
grp = grp.rename(columns={"고장여부": "고장률"})
print(grp)
print("    타입별 줄 수:", ai_clean["제품타입"].value_counts().to_dict())
# ★ H 는 161줄 중 고장 12대입니다. 고장률 차이 1~2%p 는 겨우 몇 대 차이입니다.
print("    타입별 고장 대수:", ai_clean.groupby("제품타입")["고장여부"].sum().to_dict())


# =============================================
# 13. AI4I 상관 분석과 시각화
# =============================================
# AI4I 는 열 이름이 분명합니다. SECOM 은 sensor_09 같은 익명 번호였는데
# 여기는 공구마모·토크라서 발견을 현실 언어로 바로 해석할 수 있습니다.
# 열이 적으니 heatmap 에 annot=True 로 숫자까지 함께 적습니다.
#   annot = 칸마다 숫자를 써 넣어라 / fmt=".2f" = 소수 둘째 자리까지

print("=" * 60)
print("[13] AI4I 상관 - 측정값끼리, 그리고 고장여부와")
pair = ai_corr.loc["회전속도_rpm", "토크_Nm"]
print("    회전속도 - 토크 상관: %.3f" % pair)
# 교재는 "회전속도와 토크는 보통 반대로 움직인다" 고 합니다. 이 샘플에서는 -0.039 로 아주 약합니다.
# 교재 설명과 내 숫자가 다르면 내 숫자를 믿고 적습니다. 상관은 직선 관계만 잽니다 (산점도로 확인).
print("    공기온도 - 공정온도 상관: %.3f" % ai_corr.loc["공기온도_K", "공정온도_K"])
ai_top = ai_corr["고장여부"].drop("고장여부").abs().sort_values(ascending=False)
ai_best = ai_top.index[0]
print("    고장여부와 가장 관련 큰 측정값:", ai_best, "(%.3f)" % ai_top.iloc[0])

plt.figure(figsize=(8, 6))
sns.heatmap(ai_corr, cmap="coolwarm", center=0, annot=True, fmt=".2f")
plt.title("AI4I 측정값 상관 heatmap")
plt.tight_layout()
plt.show()
plt.close()

# 두 값 관계는 산점도 - 회전속도와 토크, 고장은 색으로
plt.figure(figsize=(7, 5))
sns.scatterplot(data=ai_clean, x="회전속도_rpm", y="토크_Nm", hue="고장여부", alpha=0.6)
plt.title("회전속도 vs 토크 (고장여부별)")
plt.tight_layout()
plt.show()
plt.close()
print("    그림 2장 (heatmap · 산점도)")


# =============================================
# 14. AI4I 리포트, 그리고 두 리포트 비교·공유
# =============================================
# 같은 4단 구조로 씁니다. 구조가 같으니 이번엔 훨씬 빠릅니다.
#   내용  - 제품타입별 고장 비율 차이, 공구마모와 고장의 관계
#   결론  - 공구마모가 일정 수준을 넘으면 교체하도록 점검 주기 정하기
#
# 공구마모 "일정 수준" 을 숫자로 정하려면 고장 난 줄의 공구마모부터 봅니다.

print("=" * 60)
print("[14] AI4I 분석 리포트")
wear_fail = ai_clean.loc[ai_clean["고장여부"] == 1, "공구마모_min"]
wear_ok = ai_clean.loc[ai_clean["고장여부"] == 0, "공구마모_min"]
print("    공구마모 중앙값 - 고장 %.0f분 / 정상 %.0f분" % (wear_fail.median(), wear_ok.median()))
cut = 200
print("    공구마모 %d분 이상 줄의 고장률: %.3f / 미만: %.3f"
      % (cut,
         ai_clean.loc[ai_clean["공구마모_min"] >= cut, "고장여부"].mean(),
         ai_clean.loc[ai_clean["공구마모_min"] < cut, "고장여부"].mean()))
# 고장 난 줄의 중앙값이 200분이라 200 을 잡았습니다. 넘는 줄은 고장률이 약 3.7배(0.140 / 0.038).
# 그래도 200분은 사람이 고른 기준입니다. 180·220 으로 바꿔 가며 돌려 보세요.

worst = grp["고장률"].idxmax()  # 고장률이 가장 높은 타입
report2 = {
    "1. 개요": f"밀링머신 데이터 {len(ai_clean)}행 · 8열. 목적: 고장과 관련 큰 측정값과 제품타입 찾기",
    "2. 전처리": f"결측 0 · 중복 {len(ai) - len(ai_clean)}줄. 토크 IQR 이상치 {int(tq_flag.sum())}개는 "
    f"고장이 없지만 수가 적고 값이 말이 되어 보존. 제품타입은 범주형이라 평균에서 제외",
    "3. 발견": f"고장률 최고 타입 {worst}({grp.loc[worst, '고장률']:.3f}). "
    f"고장여부와 상관 1위 {ai_best}({ai_top.iloc[0]:.3f}). 고장 {int(ai_clean['고장여부'].sum())}건뿐이라 해석 주의",
    "4. 결론": f"공구마모 {cut}분을 넘으면 교체하도록 점검 주기 설정. "
    f"고장률·공구마모 평균이 가장 높은 {worst} 타입부터 우선 점검",
}
for k, txt in report2.items():
    print("   ", k)
    print("       ", txt)

# 두 리포트를 나란히 펼쳐서 같은 점과 다른 점을 한 줄씩 정리합니다.
#   항목          같았던 것        달랐던 것
#   흐름          7단계 동일       없음
#   전처리        절차 동일        결측 비중 (SECOM 많음 / AI4I 없음)
#   그룹 비교     방식 동일        판정 vs 제품타입
#   리포트        4단 구조 동일    담긴 내용
# "뼈대는 같고 살만 달라진다" - 이걸 몸으로 느꼈다면 오늘 목표 달성입니다.

print()
print("[14-1] 두 리포트 나란히 - 저장해서 옆 사람과 공유")
compare = pd.DataFrame({"SECOM": report1, "AI4I": report2})
compare.index.name = "구조"
compare.to_csv(os.path.join(OUT, "리포트_비교.csv"), encoding="utf-8-sig")
print("    저장:", OUT_SHOW + "/리포트_비교.csv", compare.shape)
same_diff = pd.DataFrame(
    {
        "같았던 것": ["7단계 동일", "절차 동일", "방식 동일", "4단 구조 동일"],
        "달랐던 것": ["없음", "결측 비중", "판정 vs 제품타입", "담긴 내용"],
    },
    index=["흐름", "전처리", "그룹 비교", "리포트"],
)
print(same_diff)

print()
print("[14-2] 만든 파일 (", OUT_SHOW, ")")
for name in sorted(os.listdir(OUT)):
    print("    ", name)


# =============================================
# 마무리 - 오늘 세운 것
# =============================================
# 오늘 외울 문장 하나 - "데이터가 바뀌어도 분석의 뼈대는 같다"
#
# 7단계 한 줄씩
#   불러오기     pd.read_csv(..., encoding="utf-8-sig")
#   구조 파악    shape · info() · isna().sum() · describe() · duplicated().sum()
#   결측 처리    비율 계산 -> 30% 초과 drop -> 나머지 fillna(median(numeric_only=True))
#   이상치·중복  IQR(Q1 - 1.5IQR ~ Q3 + 1.5IQR) 로 찾고, 판정과 겹쳐 보고, 지우기 전에 판단
#                drop_duplicates -> to_csv(index=False)
#   통계·상관    mean · median · std · groupby().agg() · corr()["정답열"].abs().sort_values()
#   시각화       분포 histplot · 이상치 boxplot · 관계 scatterplot · 상관 heatmap
#   리포트       개요 · 전처리 · 발견 · 결론. 결론 = 사실 + 다음 행동
#
# 오늘 밟은 함정
#   ① 글자 열이 섞인 표에 median()·mean() -> numeric_only=True          (3번 · 11번)
#   ② 중앙값으로 채우면 표준편차가 실제보다 작아 보인다                  (3-2)
#   ③ 이상치를 판단 없이 지우면 고장 신호도 같이 사라진다                 (4-2 · 11번)
#   ④ 상관 1위는 늘 자기 자신. 그리고 상관은 인과가 아니다               (7번)
#   ⑤ UID 처럼 숫자라고 다 측정값은 아니다                               (10-2)
#   ⑥ 불량·고장이 몇십 줄뿐이면 그룹 평균 차이는 우연일 수 있다            (1-2 · 12번)
#
# 이제 어떤 데이터를 만나도 이 흐름을 떠올릴 수 있습니다.
