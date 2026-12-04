# ============================================================
# 06. 제조데이터 종합실습 — 쉬운정리 (5단계)
# ============================================================
# 이 단원 한 줄: 데이터가 바뀌어도 분석 뼈대(열고, 살피고, 닦고, 재고, 그리고, 적는다)는 같다.
#
# 1단계. 준비하고 첫 점검하기      — 도구·주소, 분석 순서 7단계, SECOM 데이터, 첫 점검 5가지, 파일 불러오기
# 2단계. 빈칸 다루기               — describe 와 빈칸 비율, 지울까 채울까(30%), 처리 적용
# 3단계. 이상한 값과 중복 다루기   — IQR, 센서 전체 훑기, 불량과 겹쳐 보기, 중복 지우고 저장
# 4단계. 재고, 그리고, 적기        — 평균·그룹 통계, 상관, 그래프 고르기, heatmap, 리포트 4단
# 5단계. 새 데이터(AI4I)에 반복    — 같은 흐름, UID 함정, 타입별 비교, 공구마모 기준, 리포트, 비교
# 실습: 8개 (1단계 끝, 2단계 중간·끝, 3단계 중간, 4단계 3개, 5단계 초반) + 따라 해 보기 2개(맨 끝)
#
# 필요한 것: data 폴더(이 파일 옆) + pip install pandas matplotlib seaborn
# 실행: 이 폴더에서  python 06_제조데이터_종합실습_쉬운정리.py   (그래프 창은 닫아야 다음으로 넘어가요)
# 새로 생기는 것: outputs 폴더 (정제 CSV, 리포트 txt, heatmap png)
# ============================================================


# ============================================================
# 1단계. 준비하고 첫 점검하기
# ============================================================
print("\n\n" + "=" * 60 + "\n  " + '1단계. 준비하고 첫 점검하기' + "\n" + "=" * 60)  # (터미널 구분선)

# ------------------------------------------------------------
# 1-1. 도구 꺼내고 파일 주소 만들기  (준비)
# ------------------------------------------------------------
print("\n--- " + '1-1. 도구 꺼내고 파일 주소 만들기 (준비)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 도구를 꺼내고, 그래프 한글 설정을 하고, CSV(쉼표로 칸을 나눈 표 파일) 주소를 만들어요.
# 예시: 요리 전에 도마와 칼을 꺼내고 재료 위치를 확인하는 것과 같아요.
import os                                      # 파일·폴더 주소 도구
import numpy as np                             # 숫자 도구 (np 로 줄여 불러요)
import pandas as pd                            # 표 도구 (pd 로 줄여 불러요)
import seaborn as sns                          # 그래프 도구 1
import matplotlib.pyplot as plt                # 그래프 도구 2

plt.rcParams["font.family"] = "Malgun Gothic"  # 그래프 한글이 안 깨지게 (외우지 말고 복사)
plt.rcParams["axes.unicode_minus"] = False     # 마이너스 기호가 안 깨지게
pd.set_option("display.width", 120)            # 표가 중간에 꺾이지 않게 화면 폭을 넓혀요

folder = os.path.dirname(os.path.abspath(__file__))        # 이 파일이 들어 있는 폴더 주소
secom_path = os.path.join(folder, "data", "06_공정센서.csv")  # 데이터 1 파일 주소
ai4i_path = os.path.join(folder, "data", "06_AI4I_샘플.csv")  # 데이터 2 파일 주소
out_folder = os.path.join(folder, "outputs")               # 결과 파일을 넣을 폴더 주소
os.makedirs(out_folder, exist_ok=True)                     # 폴더 만들기 (이미 있어도 에러 없이)
# 화면: (아무것도 안 나와요. 준비만 한 거예요.)

# ------------------------------------------------------------
# 1-2. 결과물 두 개, 데이터 두 개
# ------------------------------------------------------------
print("\n--- " + '1-2. 결과물 두 개, 데이터 두 개' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 결과물 1 = 정제 데이터셋(깨끗하게 정리한 표), 결과물 2 = 분석 리포트(남이 읽고 행동할 수 있는 글).
#       데이터 1 = SECOM 스타일(반도체 센서), 데이터 2 = AI4I 스타일(밀링머신, 금속 깎는 기계).
# 예시: 칼질·불 조절·간 맞추기를 따로 배운 뒤 한 끼를 처음부터 끝까지 차리는 날이에요.
today = pd.DataFrame({
    "무엇": ["정제 데이터셋", "분석 리포트", "SECOM 스타일", "AI4I 스타일"],
    "설명": ["깨끗하게 정리한 표", "4단으로 쓴 글", "센서 여러 개 + 판정", "밀링머신 측정값 + 고장"],
}, index=["결과물 1", "결과물 2", "데이터 1", "데이터 2"])    # 2칸짜리 표 (index = 줄 이름표)
print(today)                                                   # 표 보기
print("데이터 1 파일 있나:", os.path.exists(secom_path))       # 그 주소에 파일이 있나? (True 가 정상)
print("데이터 2 파일 있나:", os.path.exists(ai4i_path))
# 화면:
#                 무엇             설명
#   결과물 1    정제 데이터셋     깨끗하게 정리한 표
#   결과물 2     분석 리포트       4단으로 쓴 글
#   데이터 1  SECOM 스타일   센서 여러 개 + 판정
#   데이터 2   AI4I 스타일  밀링머신 측정값 + 고장
#   데이터 1 파일 있나: True
#   데이터 2 파일 있나: True
# 조심: False 면 이 파일 옆에 data 폴더가 있는지 확인하세요.

# ------------------------------------------------------------
# 1-3. 분석 순서 7단계  (함정: 빈칸 건너뛰고 평균)
# ------------------------------------------------------------
print("\n--- " + '1-3. 분석 순서 7단계 (함정: 빈칸 건너뛰고 평균)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 분석에는 순서(워크플로우)가 있어요. 전처리(빈칸·이상한 값 청소)가 시간의 절반 넘게 걸려요.
# 예시: 집 청소는 위에서 아래로. 바닥부터 닦으면 먼지가 떨어져 또 닦아요.
steps = pd.DataFrame({
    "단계": ["불러오기", "구조 파악", "빈칸 처리", "이상치·중복", "통계·상관", "시각화", "리포트"],
    "도구": ["read_csv", "shape, info", "fillna, drop", "IQR, duplicated", "describe, corr", "histplot, heatmap", "개요·전처리·발견·결론"],
}, index=["STEP 1", "STEP 2", "STEP 3", "STEP 4", "STEP 5", "STEP 6", "STEP 7"])  # 7단계 표
print(steps)
print("한 줄로: 열고, 살피고, 닦고, 재고, 그리고, 적는다")
# 화면:
#               단계                 도구
#   STEP 1    불러오기           read_csv
#   STEP 2   구조 파악        shape, info
#   STEP 3   빈칸 처리       fillna, drop
#   STEP 4  이상치·중복    IQR, duplicated
#   STEP 5   통계·상관     describe, corr
#   STEP 6     시각화  histplot, heatmap
#   STEP 7     리포트       개요·전처리·발견·결론
#   한 줄로: 열고, 살피고, 닦고, 재고, 그리고, 적는다

# 빈칸(np.nan = "숫자가 아님")을 건너뛰고 바로 평균을 내면?
values = np.array([70, 72, np.nan, 74])   # 온도 4개, 세 번째가 빈칸
print(np.mean(values))                    # numpy 평균: 빈칸이 끼면 nan
series = pd.Series(values)                # 같은 값을 pandas 열(Series)에 담아요
print(series.mean())                      # pandas 평균: 빈칸을 빼고 계산
print(series.count(), len(series))        # count = 빈칸 아닌 개수, len = 전체 개수
# 화면:
#   nan
#   72.0
#   3 4
# 조심: pandas 는 에러 없이 72.0 을 줬지만 4개가 아니라 3개로 낸 평균이에요. 조용히 넘어가는 쪽이 더 위험해요.

# ------------------------------------------------------------
# 1-4. SECOM 은 어떤 데이터일까
# ------------------------------------------------------------
print("\n--- " + '1-4. SECOM 은 어떤 데이터일까' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 반도체 공장 센서 데이터예요. 줄 하나 = 제품 하나, 열 하나 = 센서 하나, 마지막 열 판정은
#       통과 -1 / 불량 1 이에요 (0 과 1 이 아니에요!). 불량은 적고, 빈칸과 이상치가 숨어 있어요.
# 예시: 학생 20명이 과목 5개를 본 성적표, 마지막 칸이 합격/불합격이에요.
secom = pd.read_csv(secom_path, encoding="utf-8-sig")   # CSV 를 읽어 표로 (utf-8-sig = 한글 안 깨지게)
print(secom.columns)                                    # 열 이름들
print(secom["판정"].unique())                           # 중복 없이 한 번씩만 = 판정에 어떤 값이 있나
# 화면:
#   Index(['측정시각', 'sensor_01', 'sensor_02', 'sensor_03', 'sensor_04', 'sensor_05', '판정'], dtype='str')
#   [-1  1]
# 뜻: 판정이 -1/1 이라서 판정 평균은 "불량 비율"이 아니에요. (AI4I 는 0/1 이라 평균이 곧 비율, 5-1 에서 비교)

# ------------------------------------------------------------
# 1-5. 첫 점검 다섯 가지
# ------------------------------------------------------------
print("\n--- " + '1-5. 첫 점검 다섯 가지' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 어떤 데이터든 첫 5분에 크기(shape), 자료형(info), 빈칸(isna().sum()), 이상한 값(describe),
#       중복(duplicated().sum())을 봐요. 문제를 일부러 넣은 5줄 표(mini)로 먼저 연습해요.
# 예시: 처음 가는 길은 운전 전에 지도부터 봐요.
mini = pd.DataFrame({
    "id": [1, 2, 3, 4, 4],
    "온도": [41.2, 142.0, np.nan, 40.1, 40.1],      # 142.0 은 너무 커요, 빈칸 하나
    "진동": [np.nan, 0.8, 0.7, np.nan, np.nan],     # 빈칸 셋
    "판정": [-1, -1, 1, -1, -1],                    # 마지막 두 줄은 똑같아요
})
print(mini)
# 화면:
#      id     온도   진동  판정
#   0   1   41.2  NaN  -1
#   1   2  142.0  0.8  -1
#   2   3    NaN  0.7   1
#   3   4   40.1  NaN  -1
#   4   4   40.1  NaN  -1

print(mini.shape)          # (줄 수, 열 수)
# 화면: (5, 4)

mini.info()                # 열마다 값 개수(Non-Null)와 자료형(Dtype). print 로 안 감싸요.
# 화면:
#   RangeIndex: 5 entries, 0 to 4
#    #   Column  Non-Null Count  Dtype
#    0   id      5 non-null      int64
#    1   온도      4 non-null      float64
#    2   진동      2 non-null      float64
#    3   판정      5 non-null      int64
#   dtypes: float64(2), int64(2)
# 뜻: 5보다 작으면 빈칸이 있어요. int64 = 정수, float64 = 소수. (memory usage 줄은 컴퓨터마다 달라서 뺐어요)

print(mini.isna().sum())   # 칸마다 "빈칸이냐?" 묻고 열마다 "예"를 세요 (info 와 더하면 5)
# 화면:
#   id    0
#   온도    1
#   진동    3
#   판정    0
#   dtype: int64

print(mini.describe())     # 개수·평균·표준편차·최소·사분위수·최대. 평균보다 min/max 를 먼저 봐요.
# 화면:
#               id          온도        진동        판정
#   count  5.00000    4.000000  2.000000  5.000000
#   (mean, std, 25%, 50%, 75% 줄은 생략)
#   min    1.00000   40.100000  0.700000 -1.000000
#   max    4.00000  142.000000  0.800000  1.000000
# 뜻: 온도 max 142.0 이 혼자 커요. "이상치 의심"이에요.

print(mini.duplicated().sum())   # "앞에 똑같은 줄이 있었나?"를 줄마다 묻고 "예"를 세요
# 화면: 1
# 뜻: 5줄 표에서 문제 셋(빈칸, 142.0, 중복)을 다 찾았어요. 결과물 1 은 이 셋을 모두 처리한 표예요.

# ------------------------------------------------------------
# 1-6. 진짜 파일 불러와서 구조 보기
# ------------------------------------------------------------
print("\n--- " + '1-6. 진짜 파일 불러와서 구조 보기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: secom 에 첫 점검을 해요. 크기, 앞부분, 자료형, 판정 분포(불량 비율)를 봐요.
# 예시: 새 학급 출석부를 받으면 몇 명인지, 합격/불합격이 몇 명인지부터 봐요.
print(secom.shape)    # (줄, 열)
print(secom.head())   # 맨 위 5줄
secom.info()          # 열마다 값 개수와 자료형
# 화면:
#   (20, 7)
#       측정시각  sensor_01  sensor_02  sensor_03  sensor_04  sensor_05  판정
#   0  08:00         80      284.0      322.0      274.0        860  -1
#   1  08:04         85      290.0        NaN        NaN        859  -1
#   2  08:08         78      294.0      323.0      281.0        861  -1
#   3  08:12         90      295.0      325.0        NaN        860  -1
#   4  08:16         82      294.0      328.0      285.0        850   1
#   RangeIndex: 20 entries, 0 to 19
#    #   Column     Non-Null Count  Dtype
#    0   측정시각       20 non-null     str
#    1   sensor_01  20 non-null     int64
#    2   sensor_02  19 non-null     float64
#    3   sensor_03  17 non-null     float64
#    4   sensor_04  12 non-null     float64
#    5   sensor_05  20 non-null     int64
#    6   판정         20 non-null     int64
#   dtypes: float64(3), int64(3), str(1)
# 뜻: sensor_04 는 12개, sensor_03 은 17개, sensor_02 는 19개만 값이 있어요. (pandas 2.x 는 str 대신 object 로 나와요)

print(secom["판정"].value_counts())      # 값마다 몇 번 나오나
is_bad = secom["판정"] == 1              # 줄마다 "불량이냐?" (True/False)
bad_rate = is_bad.mean() * 100           # True=1, False=0 이라 평균 = True 비율, x100 = %
print("불량 비율(%):", bad_rate)
# 화면:
#   판정
#   -1    17
#    1     3
#   Name: count, dtype: int64
#   불량 비율(%): 15.0
# 뜻: 17 + 3 = 20 으로 검산 끝. 불량이 20줄 중 3줄뿐인 불균형 데이터예요. (진짜 SECOM 은 590열쯤이라 head 가 넘쳐요)

# [실습 ①] 열 개수, 앞 3줄, 통과(-1) 줄 수를 구하세요.
# 힌트: shape 의 두 번째 값이 열 수, head(3) 은 위 3줄, 통과는 is_bad 와 같은 방법(1 대신 -1).
practice_cols = secom.shape[1]            # shape 의 두 번째(번호 1) = 열 수
print("열 개수:", practice_cols)
print(secom.head(3))                      # 위 3줄만
is_pass = secom["판정"] == -1             # 통과면 True
print("통과 줄 수:", is_pass.sum())       # True 를 세요
# 화면:
#   열 개수: 7
#       측정시각  sensor_01  sensor_02  sensor_03  sensor_04  sensor_05  판정
#   0  08:00         80      284.0      322.0      274.0        860  -1
#   (1, 2번 줄은 위와 같아서 생략)
#   통과 줄 수: 17

# ▶ 1단계 기억: 순서는 불러오기 → 구조 → 빈칸 → 이상치 → 통계 → 그림 → 리포트이고, 새 데이터는 shape·info·isna().sum()·describe·duplicated().sum() 부터 봐요.


# ============================================================
# 2단계. 빈칸 다루기
# ============================================================
print("\n\n" + "=" * 60 + "\n  " + '2단계. 빈칸 다루기' + "\n" + "=" * 60)  # (터미널 구분선)

# ------------------------------------------------------------
# 2-1. 요약 통계로 빈칸 많은 열 찾기
# ------------------------------------------------------------
print("\n--- " + '2-1. 요약 통계로 빈칸 많은 열 찾기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: describe 의 count 가 전체 줄 수보다 작으면 그만큼 빈 거예요. 빈칸은 비율(%)로 봐요.
#       결측 비율 = 빈칸 개수 / 전체 줄 수 x 100
# 예시: 정원 20명인데 12명만 출석한 반의 평균 점수는 믿기 어려워요.
print(secom.describe())
# 화면:
#          sensor_01   sensor_02   sensor_03   sensor_04   sensor_05         판정
#   count  20.000000   19.000000   17.000000   12.000000   20.000000  20.000000
#   (mean, std, 25%, 50%, 75% 줄은 생략)
#   min    75.000000  282.000000  322.000000  274.000000  850.000000  -1.000000
#   max    92.000000  296.000000  341.000000  288.000000  871.000000   1.000000

missing_count = secom.isna().sum()                 # 열마다 빈칸 개수
missing_ratio = missing_count / len(secom) * 100   # 전체 줄 수로 나누고 x100 = %
print(missing_ratio.sort_values(ascending=False))  # 줄 세우기 (False = 큰 것부터)
# 화면:
#   sensor_04    40.0
#   sensor_03    15.0
#   sensor_02     5.0
#   sensor_01     0.0
#   측정시각          0.0
#   sensor_05     0.0
#   판정            0.0
#   dtype: float64
# 뜻: sensor_04 의 평균은 20개가 아니라 12개로 낸 평균이에요. mean 만 보면 40% 빈 열도 멀쩡해 보여서 count 를 꼭 같이 봐요.

# [실습 ②] sensor_05 요약 통계, sensor_02 빈칸 비율(%), 빈칸 비율 10% 초과 열을 구하세요.
# 힌트: 열 하나에도 describe() 가 돼요. 비율은 위의 missing_ratio, 10% 초과는 아래 2-2 의 over_30 과 같은 모양(30 대신 10).
print(secom["sensor_05"].describe())                       # 열 하나의 요약 통계
print("sensor_02 빈칸 비율:", missing_ratio["sensor_02"])  # 이름표로 그 열의 비율만
over_10 = missing_ratio[missing_ratio > 10]                # 10 보다 큰 것만 고르기
print(over_10)
# 화면:
#   count     20.000000
#   mean     860.000000
#   (std, min, 25%, 50%, 75%, max 줄은 위 describe 와 같아서 생략)
#   sensor_02 빈칸 비율: 5.0
#   sensor_03    15.0
#   sensor_04    40.0
#   dtype: float64

# ------------------------------------------------------------
# 2-2. 빈칸, 지울까 채울까 (30% 기준)  (함정 1: 채우면 표준편차가 줄어요)
# ------------------------------------------------------------
print("\n--- " + '2-2. 빈칸, 지울까 채울까 (30% 기준) (함정 1: 채우면 표준편차가 줄어요)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 30% 넘으면 열을 지우고, 30% 이하면 중앙값(줄 세운 가운데 값)으로 채워요.
#       30% 는 법칙이 아니라 처음 배울 때의 기준점이에요. 평균 대신 중앙값인 건 튀는 값에 안 흔들려서예요.
# 예시: 월급 200, 210, 220, 230만원에 한 명이 10억이면 평균은 2억이 넘고 중앙값은 220 그대로예요.
over_30 = missing_ratio[missing_ratio > 30]        # 30% 넘는 열만
print(over_30)
pay = pd.Series([200, 210, 220, 230, 100000])      # 월급 다섯 개
print(pay.mean(), pay.median())                    # 평균 vs 중앙값
# 화면:
#   sensor_04    40.0
#   dtype: float64
#   20172.0 220.0
# 뜻: sensor_04 하나만 30% 를 넘어요. 센서에도 튀는 값이 있으니(3-1) 빈칸은 중앙값으로 채워요.

# 함정 1: sensor_03(빈칸 15%)을 채우기 전후로 비교해요. (표준편차 = 평균에서 평균적으로 얼마나 떨어졌나)
before = secom["sensor_03"]                        # 채우기 전 열
filled = before.fillna(before.median())            # 빈칸을 중앙값으로 채운 새 열
std_before = before.std().round(2)                 # 표준편차, 소수 둘째 자리까지
std_after = filled.std().round(2)
print("채우기 전: 개수", before.count(), "중앙값", before.median(), "표준편차", std_before)
print("채운 뒤  : 개수", filled.count(), "중앙값", filled.median(), "표준편차", std_after)
# 화면:
#   채우기 전: 개수 17 중앙값 330.0 표준편차 6.22
#   채운 뒤  : 개수 20 중앙값 330.0 표준편차 5.72
# 조심: 새로 넣은 3개가 전부 한 값이라 흩어짐이 실제보다 작아 보여요. 리포트에 "무엇을 무엇으로 채웠는지" 꼭 적어요.

# ------------------------------------------------------------
# 2-3. 빈칸 처리 적용하고 확인하기  (함정: numeric_only)
# ------------------------------------------------------------
print("\n--- " + '2-3. 빈칸 처리 적용하고 확인하기 (함정: numeric_only)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 30% 넘는 열을 지우고(먼저), 남은 빈칸을 중앙값으로 채워요(나중). 지울 열을 먼저 채우면 헛일이에요.
# 예시: 출석이 너무 적은 반은 평균 내기를 포기하고, 한두 명 빠진 반은 반 평균으로 채워요.
drop_cols = list(over_30.index)                    # 지울 열 이름 목록
print(drop_cols)
secom_clean = secom.drop(columns=drop_cols)        # 그 열을 뺀 새 표
print(secom.shape, secom_clean.shape)
# 화면:
#   ['sensor_04']
#   (20, 7) (20, 6)

medians = secom_clean.median(numeric_only=True)    # 숫자 열만 열마다 중앙값
secom_clean = secom_clean.fillna(medians)          # 같은 열 이름끼리 짝지어 채우기
missing_left = secom_clean.isna().sum()            # 남은 빈칸 (합이 0 이면 성공)
print(medians)
print("남은 빈칸:", missing_left.sum())
# 화면:
#   sensor_01     82.5
#   sensor_02    290.0
#   sensor_03    330.0
#   sensor_05    860.0
#   판정            -1.0
#   dtype: float64
#   남은 빈칸: 0
# 조심: numeric_only=True 를 빼면 에러가 나요.
#   틀린 코드: secom_clean.median()
#   에러: TypeError: Cannot perform reduction 'median' with string dtype
#   왜: 측정시각은 글자 열이라 중앙값을 못 내요. "숫자 열만" 하라고 알려 줘야 해요.

rows_kept = secom.drop(columns=drop_cols).dropna()   # 비교용: 빈칸 있는 줄을 통째로 지우면?
print("빈칸 있는 줄을 지웠다면 남는 줄:", len(rows_kept))
# 화면: 빈칸 있는 줄을 지웠다면 남는 줄: 16
# 뜻: 한 칸만 비어도 그 줄이 통째로 지워져 20줄 중 16줄만 남아요. 열을 지울지, 줄을 지울지, 채울지 고르는 게 빈칸 처리예요.

# [실습 ③] 30% 초과 열을 지운 새 표(practice_clean)를 만들고, 남은 빈칸을 중앙값으로 채운 뒤, 남은 빈칸 합과 열 수 변화를 확인하세요.
# 힌트: 2-3 의 drop(columns=...) 와 median(numeric_only=True) + fillna. 열 수는 shape[1].
practice_clean = secom.drop(columns=drop_cols)                                         # 새 이름이라 secom_clean 은 안 건드려요
practice_clean = practice_clean.fillna(practice_clean.median(numeric_only=True))       # 숫자 열 빈칸을 중앙값으로
practice_left = practice_clean.isna().sum()                                            # 남은 빈칸
print("남은 빈칸:", practice_left.sum())
print("열 수:", secom.shape[1], "→", practice_clean.shape[1])
# 화면:
#   남은 빈칸: 0
#   열 수: 7 → 6

# ▶ 2단계 기억: 빈칸은 비율로 보고, 30% 초과는 drop(columns=목록) 먼저, 나머지는 fillna(median(numeric_only=True)) 나중에. 채우면 표준편차가 줄어요.


# ============================================================
# 3단계. 이상한 값과 중복 다루기
# ============================================================
print("\n\n" + "=" * 60 + "\n  " + '3단계. 이상한 값과 중복 다루기' + "\n" + "=" * 60)  # (터미널 구분선)

# ------------------------------------------------------------
# 3-1. 이상한 값은 오류일까 신호일까, IQR
# ------------------------------------------------------------
print("\n--- " + '3-1. 이상한 값은 오류일까 신호일까, IQR' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 이상치(동떨어진 값)는 바로 지우지 말고 먼저 판단해요. 측정 오류면 제거·보정, 진짜 설비 문제 신호면 보존해요.
#       (고장 전 징후를 보고 미리 정비하는 예지보전에서는 이상치가 곧 신호일 때가 많아요.)
#       자는 IQR: Q1(아래 25% 값), Q3(아래 75% 값), IQR = Q3 - Q1.
#       정상 범위 = (Q1 - 1.5 x IQR) ~ (Q3 + 1.5 x IQR), 밖이면 이상치 후보예요.
# 예시: 키를 줄 세워 가운데 절반의 폭을 재고, 그 1.5배보다 멀리 선 친구는 "눈에 띄는" 거지 틀린 게 아니에요.
temps = mini["온도"]                                  # 1-5 작은 표의 온도 (빈칸은 저절로 빠져요)
lower_quarter = temps.quantile(0.25)                  # Q1
upper_quarter = temps.quantile(0.75)                  # Q3
middle_width = (upper_quarter - lower_quarter).round(2)   # IQR
print("Q1:", lower_quarter, "Q3:", upper_quarter, "IQR:", middle_width)
# 화면: Q1: 40.1 Q3: 66.4 IQR: 26.3

low_limit = (lower_quarter - 1.5 * middle_width).round(2)    # 정상 범위 아래 끝
high_limit = (upper_quarter + 1.5 * middle_width).round(2)   # 정상 범위 위 끝
outliers = temps[(temps < low_limit) | (temps > high_limit)] # 작다 또는(|) 크다. 괄호 필수
print("정상 범위:", low_limit, "~", high_limit)
print(outliers)
# 화면:
#   정상 범위: 0.65 ~ 105.85
#   1    142.0
#   Name: 온도, dtype: float64
# 뜻: 142.0 이 걸렸어요(찾기). 판정이 -1(통과)인 줄이라 신호보다 측정 오류가 의심되지만 값 하나로 결론 내지는 않아요(판단).
#     값이 4개뿐이라 거친 계산이에요. 실제론 이렇게 적은 값에 IQR 을 안 써요. 순서만 익혀요.

# ------------------------------------------------------------
# 3-2. IQR 로 이상한 값 개수 세기  (함정: 0개는 "이 센서만" 고르다는 뜻)
# ------------------------------------------------------------
print("\n--- " + '3-2. IQR 로 이상한 값 개수 세기 (함정: 0개는 "이 센서만" 고르다는 뜻)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 3-1 계산을 진짜 센서 sensor_03(빈칸 처리한 secom_clean)에 적용해요.
# 예시: 반 키의 정상 범위를 정하고 밖에 있는 친구가 몇 명인지 세요.
sensor = secom_clean["sensor_03"]                     # sensor_03 열
lower_quarter = sensor.quantile(0.25)
upper_quarter = sensor.quantile(0.75)
middle_width = (upper_quarter - lower_quarter).round(2)
print("Q1:", lower_quarter, "Q3:", upper_quarter, "IQR:", middle_width)
# 화면: Q1: 326.75 Q3: 334.5 IQR: 7.75

low_limit = (lower_quarter - 1.5 * middle_width).round(2)
high_limit = (upper_quarter + 1.5 * middle_width).round(2)
is_outlier = (sensor < low_limit) | (sensor > high_limit)    # 줄마다 "범위 밖이냐?"
print("정상 범위:", low_limit, "~", high_limit)
print("이상치 개수:", is_outlier.sum())                       # True 의 개수
print("실제 최솟값, 최댓값:", sensor.min(), sensor.max())     # 범위 안인지 검산
# 화면:
#   정상 범위: 315.12 ~ 346.12
#   이상치 개수: 0
#   실제 최솟값, 최댓값: 322.0 341.0
# 조심: 0개는 "이 센서는 고르다"일 뿐 "데이터 전체에 이상 없음"이 아니에요. 3-4 에서 센서 전체를 훑어요.

# ------------------------------------------------------------
# 3-3. 똑같은 줄 지우고 파일로 저장하기  (결과물 1)
# ------------------------------------------------------------
print("\n--- " + '3-3. 똑같은 줄 지우고 파일로 저장하기 (결과물 1)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 중복 줄을 하나만 남기고 깨끗해진 표를 CSV 로 저장해요. 같은 기록이 두 번이면 통계가 틀어져요.
# 예시: 같은 영수증이 2장이면 가계부에는 한 번만 적어요.
dup_rows = secom_clean.duplicated(keep=False)      # keep=False: 짝꿍까지 전부 True (기본값은 두 번째부터만)
print(secom_clean[dup_rows])                       # True 인 줄만 보기
print("지울 줄 개수:", secom_clean.duplicated().sum())   # 기본값으로 세면 "지울 줄" 수
# 화면:
#        측정시각  sensor_01  sensor_02  sensor_03  sensor_05  판정
#   0   08:00         80      284.0      322.0        860  -1
#   19  08:00         80      284.0      322.0        860  -1
#   지울 줄 개수: 1
# 뜻: 맨 위와 맨 아래 줄이 측정시각까지 똑같아요. 지울 건 두 번째 1줄이에요.

secom_final = secom_clean.drop_duplicates()                      # 똑같은 줄 중 하나만 남겨요
clean_path = os.path.join(out_folder, "06_SECOM_정제완료.csv")   # 저장 주소
secom_final.to_csv(clean_path, index=False, encoding="utf-8-sig")  # CSV 로 저장 (index=False: 줄 번호는 저장 안 함)
check = pd.read_csv(clean_path, encoding="utf-8-sig")            # 저장한 걸 다시 읽어 확인
print(secom_clean.shape, "→", secom_final.shape)
print("다시 읽은 표 크기:", check.shape)
# 화면:
#   (20, 6) → (19, 6)
#   다시 읽은 표 크기: (19, 6)

check_missing = check.isna().sum()                 # 다시 읽은 표의 빈칸
print("빈칸 합계:", check_missing.sum())
print("중복 줄 개수:", check.duplicated().sum())
# 화면:
#   빈칸 합계: 0
#   중복 줄 개수: 0
# 뜻: 20줄 → 19줄, 열 6개, 빈칸 0, 중복 0. 이게 결과물 1 이에요. 파일은 outputs 폴더에 생겨요.

# [실습 ④] secom_clean 의 sensor_02 로 정상 범위와 이상치 개수를 구하고, 중복 줄 번호(짝꿍까지)와 저장한 정제본 크기를 찍으세요.
# 힌트: 3-1~3-2 의 quantile 과 1.5 x IQR (열 이름만 바꿔요). 중복은 3-3 의 duplicated(keep=False) 와 check.
practice_values = secom_clean["sensor_02"]                    # sensor_02 열
practice_q1 = practice_values.quantile(0.25)                  # Q1
practice_q3 = practice_values.quantile(0.75)                  # Q3
practice_width = practice_q3 - practice_q1                    # IQR
practice_low = practice_q1 - 1.5 * practice_width             # 아래 끝
practice_high = practice_q3 + 1.5 * practice_width            # 위 끝
print("정상 범위:", practice_low, "~", practice_high)
practice_mask = (practice_values < practice_low) | (practice_values > practice_high)   # 범위 밖이면 True
print("이상치 개수:", practice_mask.sum())
practice_dup = secom_clean.index[secom_clean.duplicated(keep=False)]    # 중복 줄의 번호(index)
print("중복 줄 번호:", list(practice_dup))
print("저장한 정제본 크기:", check.shape)
# 화면:
#   정상 범위: 274.5 ~ 304.5
#   이상치 개수: 0
#   중복 줄 번호: [0, 19]
#   저장한 정제본 크기: (19, 6)

# ------------------------------------------------------------
# 3-4. 0개가 나와도 센서 전체를 훑기  (함정 2)
# ------------------------------------------------------------
print("\n--- " + '3-4. 0개가 나와도 센서 전체를 훑기 (함정 2)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: sensor_03 이 깨끗해도 표 전체가 깨끗한 건 아니에요. 센서를 하나씩 꺼내 같은 계산을 반복(for)해요.
#       (sensor_04 는 2-3 에서 지웠으니 빼요.)
# 예시: 과목 하나만 만점이라고 "모든 과목이 만점"이라 하면 안 돼요.
sensor_names = ["sensor_01", "sensor_02", "sensor_03", "sensor_05"]   # 훑을 센서 이름 상자
for name in sensor_names:                                              # 이름을 하나씩 꺼내 name 에 넣고 아래를 반복
    values = secom_final[name]                                         # 그 센서 열
    lower_quarter = values.quantile(0.25)                              # (아래 세 줄은 IQR 계산)
    upper_quarter = values.quantile(0.75)
    middle_width = upper_quarter - lower_quarter
    is_outlier = (values < lower_quarter - 1.5 * middle_width) | (values > upper_quarter + 1.5 * middle_width)
    print(name, "이상치 개수:", is_outlier.sum())                      # 결과 보기
# 화면:
#   sensor_01 이상치 개수: 0
#   sensor_02 이상치 개수: 0
#   sensor_03 이상치 개수: 0
#   sensor_05 이상치 개수: 4
# 조심: sensor_03 이 0개라고 "이상 없음, 끝"이면 sensor_05 의 4개를 놓쳐요. 센서마다 따로 재요.

# ------------------------------------------------------------
# 3-5. 이상한 값과 불량을 겹쳐 보기
# ------------------------------------------------------------
print("\n--- " + '3-5. 이상한 값과 불량을 겹쳐 보기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: sensor_05 이상치가 불량(판정 1)과 겹치는지 crosstab(두 열의 값 조합마다 줄 수를 세는 표)으로 봐요.
#       불량이 이상치에 몰려 있으면 "진짜 신호"라 보존하고, 상관없이 흩어졌으면 "측정 오류"를 의심해요.
# 예시: "지각한 학생"과 "시험에 떨어진 학생"을 겹쳐 세요. 지각생 중에 떨어진 학생이 많으면 단서예요.
values = secom_final["sensor_05"]                           # sensor_05 열
lower_quarter = values.quantile(0.25)                       # (아래 네 줄은 IQR 계산)
upper_quarter = values.quantile(0.75)
middle_width = (upper_quarter - lower_quarter).round(2)
low_limit = (lower_quarter - 1.5 * middle_width).round(2)
high_limit = (upper_quarter + 1.5 * middle_width).round(2)
print("sensor_05 정상 범위:", low_limit, "~", high_limit)
# 화면: sensor_05 정상 범위: 856.0 ~ 864.0

is_outlier = (values < low_limit) | (values > high_limit)   # 범위 밖이면 True
table = pd.crosstab(is_outlier, secom_final["판정"])        # 이상치 여부 x 판정 조합별 줄 수
print(table)
# 화면:
#   판정         -1   1
#   sensor_05
#   False      15   0
#   True        1   3
# 뜻: 세로는 이상치인가, 가로는 판정. 이상치 4줄 중 불량이 3줄, 정상 범위 안의 불량은 0줄이에요(불량이 전부 이상치 안).

bad_values = secom_final.loc[secom_final["판정"] == 1, "sensor_05"]   # loc[조건, 열]: 불량 줄의 sensor_05 만
print(bad_values.sort_values())                                      # 작은 것부터
# 화면:
#   4     850
#   17    851
#   11    871
#   Name: sensor_05, dtype: int64
# 뜻: 불량 3줄은 850, 851(아래로 벗어남), 871(위로 벗어남)이에요.
#     공장에서는 이상치를 판단 없이 다 지웠다면 불량 3줄이 통째로 사라져 불량을 분석할 수 없어요. 그래서 보존해요(이상치 판단 완료).

# ▶ 3단계 기억: IQR 로 범위 밖 값을 찾고(((값<아래 끝)|(값>위 끝)).sum()), 센서를 전부 훑고, crosstab 으로 불량과 겹쳐 본 뒤에 오류인지 신호인지 판단해서 지워요. 중복은 drop_duplicates 후 저장하고 다시 읽어 확인해요.


# ============================================================
# 4단계. 재고, 그리고, 적기
# ============================================================
print("\n\n" + "=" * 60 + "\n  " + '4단계. 재고, 그리고, 적기' + "\n" + "=" * 60)  # (터미널 구분선)
# 통계는 어려운 수학이 아니라 데이터 성격을 읽는 도구예요. 평균과 중앙값이 비슷하면 고른 분포예요.

# ------------------------------------------------------------
# 4-1. 평균·중앙값·표준편차 보기
# ------------------------------------------------------------
print("\n--- " + '4-1. 평균·중앙값·표준편차 보기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 센서 하나의 대표 숫자 셋을 구하고 "평균 - 중앙값"이 0 에 가까운지(고른 분포인지) 봐요.
#       저장한 정제본에서 이어 가는 게 실무 습관이에요. 앞 단계를 다시 안 돌려도 되니까요.
# 예시: 점수 [70,72,74,76,78] 은 평균=중앙값=74(고름). [70,72,74,76,100] 은 평균 78.4 > 중앙값 74(100점 하나가 끌어올림).
df = pd.read_csv(clean_path, encoding="utf-8-sig")   # 3-3 에서 저장한 정제본을 다시 읽어요 (앞으로 df)
sensor = df["sensor_05"]
average = sensor.mean().round(2)                     # 평균
middle = sensor.median().round(2)                    # 중앙값
spread = sensor.std().round(2)                       # 표준편차
print("sensor_05 평균:", average, "중앙값:", middle, "표준편차:", spread)
print("평균 - 중앙값:", (average - middle).round(2))
# 화면:
#   sensor_05 평균: 860.0 중앙값: 860.0 표준편차: 4.51
#   평균 - 중앙값: 0.0

sensor = df["sensor_03"]                             # 같은 계산을 sensor_03 에도
average = sensor.mean().round(2)
middle = sensor.median().round(2)
print("sensor_03 평균:", average, "중앙값:", middle)
print("평균 - 중앙값:", (average - middle).round(2))
# 화면:
#   sensor_03 평균: 331.05 중앙값: 330.0
#   평균 - 중앙값: 1.05
# 뜻: sensor_05 는 차이 0.0(고름), sensor_03 은 1.05(조금 치우침, 중앙값으로 채운 3칸이 330 에 몰려서예요).
# 조심: sensor_05 는 이상치 4개가 있는데도 차이가 0 이에요. 아래로 벗어난 값(850, 851)과 위로 벗어난 값(867, 871)이 상쇄했어요.
#       평균 - 중앙값만으로는 이상치를 못 잡아요. IQR 과 그림도 같이 봐요.

# ------------------------------------------------------------
# 4-2. 불량/통과로 나눠 비교하기  (함정 3: 불량은 3줄뿐)
# ------------------------------------------------------------
print("\n--- " + '4-2. 불량/통과로 나눠 비교하기 (함정 3: 불량은 3줄뿐)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 그룹 기준(판정)으로 나누고, 재고, 비교해요.
# 예시: 남학생과 여학생으로 나눠 키 평균을 각각 구해요.
group_result = df.groupby("판정")["sensor_01"].agg(["count", "mean", "std"])  # 판정별로 묶어 sensor_01 의 개수·평균·표준편차
print(group_result.round(2))
# 화면:
#       count   mean   std
#   판정
#   -1     16  83.06  5.35
#    1      3  84.67  5.51
# 뜻: 16 + 3 = 19 로 정제본 줄 수와 맞아요.
# 조심: 불량 평균이 조금 높아 보여도 3줄뿐이라 우연일 수 있어요.
#   틀린 결론: "불량 평균이 더 높으니 sensor_01 이 원인이다"
#   맞는 결론: "3줄뿐이라 우연일 수 있다. 데이터를 더 모은 뒤 다시 본다" (count 와 std 를 같이 적어요)

# [실습 ⑤] 정제본 df 의 크기, sensor_03 의 평균·중앙값·표준편차(소수 둘째 자리), 판정별 sensor_02 의 개수와 평균을 구하세요.
# 힌트: df 는 4-1 에서 다시 읽은 표. mean().round(2) 는 4-1, groupby(...).agg([...]) 는 4-2 와 같아요.
print("df 크기:", df.shape)
practice_s3 = df["sensor_03"]                                                  # sensor_03 열
print("평균, 중앙값, 표준편차:", practice_s3.mean().round(2), practice_s3.median().round(2), practice_s3.std().round(2))
practice_group = df.groupby("판정")["sensor_02"].agg(["count", "mean"])        # 판정별 개수와 평균
print(practice_group.round(2))
# 화면:
#   df 크기: (19, 6)
#   평균, 중앙값, 표준편차: 331.05 330.0 5.49
#       count    mean
#   판정
#   -1     16  289.44
#    1      3  291.00

# ------------------------------------------------------------
# 4-3. 상관은 인과가 아니다
# ------------------------------------------------------------
print("\n--- " + '4-3. 상관은 인과가 아니다' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 상관계수 = 두 값이 같이 움직이는 정도(-1 ~ 1). 1 에 가까우면 같이 오르고, -1 이면 반대로, 0 이면 직선 관계 없음.
#       같이 움직여도 원인은 아니에요. 숨은 제3의 요인이 둘 다 움직였을 수 있어요. 강한 상관은 "단서"일 뿐이에요.
# 예시: 아이스크림 판매와 물놀이 사고는 같이 늘지만, "여름(기온)"이 둘 다 끌어올린 거예요.
summer = pd.DataFrame({
    "기온": [5, 12, 18, 25, 31, 28],
    "아이스크림판매": [20, 35, 60, 95, 130, 110],
    "물놀이사고": [0, 1, 2, 5, 8, 6],
}, index=["1월", "3월", "5월", "7월", "8월", "9월"])   # 설명용으로 지어낸 표 (실제 통계 아님)
print(summer)
corr_ice_accident = summer["아이스크림판매"].corr(summer["물놀이사고"]).round(3)   # 열 둘의 상관계수 하나
corr_temp_ice = summer["기온"].corr(summer["아이스크림판매"]).round(3)
corr_temp_accident = summer["기온"].corr(summer["물놀이사고"]).round(3)
print("아이스크림판매 - 물놀이사고:", corr_ice_accident)
print("기온 - 아이스크림판매:", corr_temp_ice)
print("기온 - 물놀이사고:", corr_temp_accident)
# 화면:
#       기온  아이스크림판매  물놀이사고
#   1월   5       20      0
#   3월  12       35      1
#   5월  18       60      2
#   7월  25       95      5
#   8월  31      130      8
#   9월  28      110      6
#   아이스크림판매 - 물놀이사고: 0.993
#   기온 - 아이스크림판매: 0.988
#   기온 - 물놀이사고: 0.969
# 뜻: 첫 줄만 보면 "아이스크림이 사고를 부른다"처럼 보이지만 기온이 둘 다와 강하게 움직여요.
#     다음 단계에서 "판정과 상관이 큰 센서"를 찾아도 원인이 아니라 "먼저 들여다볼 단서"라고 리포트에 적어요.

# ------------------------------------------------------------
# 4-4. 상관표 만들고 순위 매기기  (함정 4: 1위는 자기 자신)
# ------------------------------------------------------------
print("\n--- " + '4-4. 상관표 만들고 순위 매기기 (함정 4: 1위는 자기 자신)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 숫자 열만 골라 상관표(열마다 다른 모든 열과의 상관을 모은 표)를 만들고 판정과 관련 큰 센서 순위를 매겨요.
#       크기만 비교할 땐 절댓값(abs, 부호를 떼고 크기만)으로 줄 세워요.
# 예시: +5 점과 -5 점은 방향은 반대지만 크기는 같아요.
numeric_table = df.select_dtypes(include=np.number)   # 자료형으로 열 고르기: 숫자 열만 (측정시각은 빠져요)
corr_table = numeric_table.corr()                     # 모든 짝의 상관표
print(corr_table.shape)
print(corr_table.round(2))
# 화면:
#   (5, 5)
#              sensor_01  sensor_02  sensor_03  sensor_05    판정
#   sensor_01       1.00       0.43       0.16      -0.17  0.11
#   sensor_02       0.43       1.00      -0.13      -0.03  0.14
#   sensor_03       0.16      -0.13       1.00      -0.06 -0.03
#   sensor_05      -0.17      -0.03      -0.06       1.00 -0.26
#   판정              0.11       0.14      -0.03      -0.26  1.00
# 뜻: 숫자 열이 5개(센서 4개 + 판정)라 5x5 예요. 대각선은 자기 자신과의 상관이라 늘 1 이에요.

bad_corr = corr_table["판정"]                          # 판정과 각 열의 상관
abs_corr = bad_corr.abs()                              # 부호 떼기
ranking = abs_corr.sort_values(ascending=False)        # 큰 것부터
print(ranking.round(3))
# 화면:
#   판정           1.000
#   sensor_05    0.263
#   sensor_02    0.136
#   sensor_01    0.114
#   sensor_03    0.031
#   Name: 판정, dtype: float64
# 조심: 1위 "판정"은 자기 자신(늘 1.0)이라 발견이 아니에요. 둘째 줄부터 읽어요.

best_sensor = ranking.index[1]                                    # 순위표의 번호 1(0부터 세니까 두 번째) = 진짜 1위
best_corr = corr_table.loc[best_sensor, "판정"].round(3)          # 부호는 상관표에서 다시 꺼내요
print("진짜 1위:", best_sensor, "부호 포함 상관:", best_corr)
group_mean = df.groupby("판정")[best_sensor].mean().round(2)      # 그 센서의 판정별 평균 (부호의 뜻 확인)
print(group_mean)
# 화면:
#   진짜 1위: sensor_05 부호 포함 상관: -0.263
#   판정
#   -1    860.50
#    1    857.33
#   Name: sensor_05, dtype: float64
# 뜻: 음수 = 불량일 때 값이 작아지는 방향이에요(불량 평균이 더 낮아요). 그런데 불량 3줄 중 2줄은 아래, 1줄은 위라
#     직선 관계만 재는 상관은 약해요(최대 1). 그래서 그림도 보고, "sensor_05 가 불량을 만든다"가 아니라 "먼저 들여다볼 이유가 있다"라고 적어요.

# [실습 ⑥] 상관표 크기, sensor_05 와의 상관을 절댓값 큰 순으로 3개, 자기 자신을 뺀 1위 이름을 찍으세요.
# 힌트: 크기는 corr_table.shape, 순위는 4-4 의 abs·sort_values(이번엔 corr_table["sensor_05"] 열). 번호 0 이 자기 자신이니 1 을 꺼내요.
print("상관표 크기:", corr_table.shape)
practice_abs = corr_table["sensor_05"].abs()                       # sensor_05 열의 상관에서 부호 떼기
practice_rank = practice_abs.sort_values(ascending=False)          # 큰 것부터
print(practice_rank.head(3).round(3))                              # 위 3개
print("자기 자신을 뺀 1위:", practice_rank.index[1])               # 0 번째는 자기 자신
# 화면:
#   상관표 크기: (5, 5)
#   sensor_05    1.000
#   판정           0.263
#   sensor_01    0.174
#   Name: sensor_05, dtype: float64
#   자기 자신을 뺀 1위: 판정

# ------------------------------------------------------------
# 4-5. 목적별 그래프 고르기
# ------------------------------------------------------------
print("\n--- " + '4-5. 목적별 그래프 고르기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 중요한 건 예쁜 그래프가 아니라 맞는 그래프예요. 보고 싶은 것이 정해지면 그래프도 정해져요.
#       값의 분포=histplot, 이상치 범위=boxplot, 두 값 관계=scatterplot, 여러 상관=heatmap
# 예시: "키가 어디에 몰렸나?"=막대(히스토그램), "유난히 큰 친구는?"=박스플롯, "키와 몸무게 관계는?"=점(산점도), "과목끼리 관계 전체는?"=히트맵.
print(pd.DataFrame({
    "그래프": ["히스토그램", "박스플롯", "산점도", "히트맵"],
    "함수": ["sns.histplot", "sns.boxplot", "sns.scatterplot", "sns.heatmap"],
}, index=["값의 분포", "이상치 범위", "두 값 관계", "여러 상관"]))
# 화면:
#             그래프               함수
#   값의 분포   히스토그램     sns.histplot
#   이상치 범위   박스플롯      sns.boxplot
#   두 값 관계    산점도  sns.scatterplot
#   여러 상관     히트맵      sns.heatmap

fig, axes = plt.subplots(2, 2, figsize=(11, 8))           # 2줄 2칸 그림판 (칸은 axes[줄, 칸], 0부터)
sns.histplot(df["sensor_05"], bins=10, ax=axes[0, 0])     # 왼쪽 위: 분포 (bins = 막대 칸 수)
axes[0, 0].set_title("값의 분포 - histplot")              # 그 칸의 제목
sns.boxplot(x=df["sensor_05"], ax=axes[0, 1])             # 오른쪽 위: 박스플롯
axes[0, 1].set_title("이상치 범위 - boxplot")
sns.scatterplot(data=df, x="sensor_05", y="sensor_03", hue="판정", ax=axes[1, 0])   # 왼쪽 아래: 점 (hue = 판정별 색)
axes[1, 0].set_title("두 값 관계 - scatterplot")
sns.heatmap(corr_table, cmap="coolwarm", center=0, ax=axes[1, 1])   # 오른쪽 아래: 상관을 색으로 (양수 빨강, 음수 파랑)
axes[1, 1].set_title("여러 상관 - heatmap")
plt.tight_layout()                                        # 칸끼리 글자가 안 겹치게
plt.show()                                                # 그림 띄우기 (창을 닫으면 다음으로)
# 그림: 네 칸이 한 장에 있어요. 왼쪽 위 분포는 860 근처 막대가 제일 높고(9개) 850 쪽과 868~871 쪽에 낮은 막대가 따로 있어요.
#   오른쪽 위는 좁은 상자 밖에 점이 왼쪽 둘(850, 851), 오른쪽 둘(867, 871)이에요.
#   왼쪽 아래는 통과(연한 점)가 858~862 에 모이고 불량 3개는 양쪽 끝에 흩어져 있어요.
#   오른쪽 아래는 5x5 이고 판정 줄과 sensor_05 칸이 연한 파랑(-0.26)이에요.

# ------------------------------------------------------------
# 4-6. 분포·이상한 값 그림
# ------------------------------------------------------------
print("\n--- " + '4-6. 분포·이상한 값 그림' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 숫자로 센 것(이상치 개수, 상관 순위)을 그림으로 다시 봐요. 숫자와 그림이 같은 말을 해야 해요.
# 예시: 계산기로 합계를 낸 뒤 눈대중으로도 "대충 맞나?" 한 번 더 봐요.
plt.figure(figsize=(7, 4))                    # 그림 한 장의 크기
sns.histplot(df["sensor_03"], bins=10)        # sensor_03 분포
plt.title("sensor_03 분포")
plt.tight_layout()
plt.show()
# 그림: 막대 10개, 330 근처가 제일 높아요(5개). 나머지는 322~341 에 1~2개씩 퍼져 있어요(제일 높은 막대는 중앙값으로 채운 자리).

plt.figure(figsize=(7, 3))
sns.boxplot(x=df["sensor_03"])                # 박스플롯: 상자 = Q1~Q3, 수염 = 1.5 x IQR 까지, 밖의 점 = 이상치 후보
plt.title("sensor_03 이상치")
plt.tight_layout()
plt.show()
# 그림: 상자 하나, 선 밖에 점이 없어요. 3-2 의 "이상치 0개"와 같은 말이에요.

fig, axes = plt.subplots(1, 3, figsize=(14, 4))                 # 공장에서는: sensor_05 로 세 칸
sns.histplot(df["sensor_05"], bins=10, ax=axes[0])
axes[0].set_title("sensor_05 분포")
sns.boxplot(x=df["sensor_05"], ax=axes[1])
axes[1].set_title("sensor_05 이상치")
sns.boxplot(data=df, x="판정", y="sensor_05", ax=axes[2])       # x = 가로(그룹), y = 세로(값): 판정별 상자
axes[2].set_title("판정별 sensor_05 (-1 통과 / 1 불량)")
plt.tight_layout()
plt.show()
# 그림: 가운데 박스플롯은 상자 양쪽 밖에 점이 둘씩 4개(3-4 의 4개)예요.
#   오른쪽 판정별은 통과(-1) 상자가 860 근처에 아주 좁고, 불량(1) 상자는 850~861 로 넓고 위로 871 까지 수염이 길어요.

# ------------------------------------------------------------
# 4-7. 상관 heatmap 그리고 저장하기  (함정: savefig 는 show 보다 먼저)
# ------------------------------------------------------------
print("\n--- " + '4-7. 상관 heatmap 그리고 저장하기 (함정: savefig 는 show 보다 먼저)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 상관표를 숫자가 적힌 색 표로 그려 png 로 저장해요.
# 예시: 성적표를 숫자로만 보는 것보다 점수가 높은 칸을 진하게 칠하면 한눈에 보여요.
plt.figure(figsize=(8, 6))
sns.heatmap(corr_table, cmap="coolwarm", center=0, annot=True, fmt=".2f")   # center=0: 0 을 흰색, annot: 칸에 숫자, fmt: 소수 둘째 자리
plt.title("센서 상관 heatmap")
heatmap_path = os.path.join(out_folder, "06_SECOM_상관_heatmap.png")        # 저장 주소
plt.savefig(heatmap_path, dpi=120)                                          # 파일로 저장 (dpi = 선명도)
plt.show()
# 그림: 5x5 색 표예요. 대각선 1.00 은 진한 빨강, sensor_01 과 sensor_02 칸(0.43)은 연한 주황, 판정과 sensor_05 칸(-0.26)은 연한 파랑이에요.
# 조심: plt.show() 다음에 plt.savefig 를 쓰면 창을 닫으면서 그림이 사라져 빈 그림이 저장돼요. savefig 가 먼저예요.

print(corr_table["sensor_05"].round(2))     # heatmap 의 sensor_05 줄을 숫자로 읽기
# 화면:
#   sensor_01   -0.17
#   sensor_02   -0.03
#   sensor_03   -0.06
#   sensor_05    1.00
#   판정          -0.26
#   Name: sensor_05, dtype: float64
# 뜻: 판정 줄(-0.26)이 4-4 의 그 숫자예요. 센서끼리는 sensor_01 과 sensor_02 가 0.43 으로 가장 진해요. 단서로만 적어요.

# [실습 ⑦] sensor_02 로 세 칸 그림 한 장(분포, 이상치, 판정별 박스플롯)을 그리세요.
# 힌트: 4-6 과 같고 열 이름만 sensor_02. 한 장에 세 칸은 plt.subplots(1, 3, ...).
fig, axes = plt.subplots(1, 3, figsize=(14, 4))             # 한 줄 세 칸 (axes[0], axes[1], axes[2])
sns.histplot(df["sensor_02"], bins=8, ax=axes[0])           # 첫째 칸: 분포
axes[0].set_title("sensor_02 분포")
sns.boxplot(x=df["sensor_02"], ax=axes[1])                  # 둘째 칸: 이상치
axes[1].set_title("sensor_02 이상치")
sns.boxplot(data=df, x="판정", y="sensor_02", ax=axes[2])   # 셋째 칸: 판정별
axes[2].set_title("판정별 sensor_02")
plt.tight_layout()
plt.show()
# 그림: 왼쪽 분포는 막대 8개, 290 근처가 제일 높아요(4개). 가운데는 점이 하나도 없어요.
#   오른쪽은 통과(-1) 상자가 넓고(286~293), 불량(1) 상자는 좁고 조금 위(289~292)예요.

# ------------------------------------------------------------
# 4-8. 분석 리포트 4단 구조  (결과물 2)
# ------------------------------------------------------------
print("\n--- " + '4-8. 분석 리포트 4단 구조 (결과물 2)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 한 일을 4단 글로 정리해요. 1.개요(데이터와 목적) 2.전처리(무엇을 얼마나 왜, 근거가 중요)
#       3.발견(이름과 숫자로) 4.결론(결론 = 데이터 사실 + 다음 행동). 사실만 나열하면 보고서, 행동까지 가리켜야 제안이에요.
# 예시: 의사가 "열을 쟀어요 / 39도예요 / 약 먹고 내일 다시 오세요"라고 말하는 것과 같아요.
raw_rows = secom.shape[0]                   # 원본 줄 수 (shape 의 0번째)
raw_cols = secom.shape[1]                   # 원본 열 수
removed_rows = raw_rows - len(df)           # 지운 줄 수
is_bad_rows = df["판정"] == 1               # 정제본에서 불량이냐?
bad_count = is_bad_rows.sum()               # 불량 줄 수
bad_percent = (bad_count / len(df) * 100).round(1)
print(raw_rows, raw_cols, removed_rows, bad_count, bad_percent)
# 화면: 20 7 1 3 15.8
# 뜻: 1-6 의 15.0% 는 중복 포함 20줄 기준, 여기 15.8% 는 중복을 지운 19줄 기준이에요. 어느 기준인지 적어 둬요.

overview = f"반도체 공정형 센서 데이터 원본 {raw_rows}행 {raw_cols}열. 목적: 불량(판정 1)과 관련이 큰 센서 찾기"   # f 글자: { } 자리에 변수 값이 들어가요
preprocess = (f"결측 30% 초과 {len(drop_cols)}개 열 제거({drop_cols[0]}), 나머지 결측은 중앙값으로 대체(흩어짐이 작아 보일 수 있음), "
              f"중복 {removed_rows}줄 제거, 결과 {len(df)}행 {df.shape[1]}열. "
              f"{best_sensor} 이상치는 불량 {bad_count}줄을 모두 포함해 신호로 보고 보존")
found = (f"판정과 상관 1위 {best_sensor}({best_corr}). 평균은 통과 {group_mean.loc[-1]} / 불량 {group_mean.loc[1]}. "
         f"단 불량이 {bad_count}줄({bad_percent}%)뿐이라 우연일 수 있고, 상관은 인과가 아님")   # loc[-1] = 판정 -1 의 평균
conclusion = f"{best_sensor} 를 우선 점검 대상으로 지정해 정비 우선순위에 반영하고, 이상치와 불량이 함께 나타난 센서는 매일 확인"
secom_report = [overview, preprocess, found, conclusion]
for title, text in zip(["1. 개요", "2. 전처리", "3. 발견", "4. 결론"], secom_report):   # zip: 제목 하나와 글 하나를 짝지어 꺼내요
    print(title)
    print("   ", text)
# 화면:
#   1. 개요
#       반도체 공정형 센서 데이터 원본 20행 7열. 목적: 불량(판정 1)과 관련이 큰 센서 찾기
#   2. 전처리
#       결측 30% 초과 1개 열 제거(sensor_04), 나머지 결측은 중앙값으로 대체(흩어짐이 작아 보일 수 있음), 중복 1줄 제거, 결과 19행 6열. sensor_05 이상치는 불량 3줄을 모두 포함해 신호로 보고 보존
#   3. 발견
#       판정과 상관 1위 sensor_05(-0.263). 평균은 통과 860.5 / 불량 857.33. 단 불량이 3줄(15.8%)뿐이라 우연일 수 있고, 상관은 인과가 아님
#   4. 결론
#       sensor_05 를 우선 점검 대상으로 지정해 정비 우선순위에 반영하고, 이상치와 불량이 함께 나타난 센서는 매일 확인
# 뜻: 숫자를 손으로 적지 않고 변수로 채우면 데이터가 바뀌어도 틀릴 일이 없어요.

report_path = os.path.join(out_folder, "06_SECOM_리포트.txt")
with open(report_path, "w", encoding="utf-8") as file:   # 쓰기 모드("w")로 열기, 블록이 끝나면 저절로 닫혀요
    file.write("SECOM 스타일 공정 데이터 분석 리포트\n\n")   # \n = 줄 바꿈
    file.write("1. 개요\n   " + overview + "\n\n")
    file.write("2. 전처리\n   " + preprocess + "\n\n")
    file.write("3. 발견\n   " + found + "\n\n")
    file.write("4. 결론\n   " + conclusion + "\n")
print("저장했어요:", os.path.basename(report_path))       # 주소에서 파일 이름만
# 화면: 저장했어요: 06_SECOM_리포트.txt
# 뜻: 위에서부터 소리 내어 읽어 봐요. 결론에 사실(sensor_05)과 행동(우선 점검)이 같이 있으면 잘 쓴 리포트예요.
#     개요의 "20행 7열"과 전처리 끝의 "19행 6열"은 시점이 다른 숫자라 어느 시점인지 적어 둬야 해요.

# ▶ 4단계 기억: 평균·중앙값·표준편차와 그룹 통계는 줄 수(count)와 같이 보고, 상관은 자기 자신을 빼고 읽으며 인과가 아니라 단서로 적고, 그림은 목적에 맞게(savefig 먼저) 고르고, 리포트는 개요·전처리·발견·결론 4단으로 쓰되 결론은 사실 + 행동이에요.


# ============================================================
# 5단계. 새 데이터(AI4I)에 똑같이 해 보기
# ============================================================
print("\n\n" + "=" * 60 + "\n  " + '5단계. 새 데이터(AI4I)에 똑같이 해 보기' + "\n" + "=" * 60)  # (터미널 구분선)

# ------------------------------------------------------------
# 5-1. 데이터가 바뀌면 같은 것, 다른 것
# ------------------------------------------------------------
print("\n--- " + '5-1. 데이터가 바뀌면 같은 것, 다른 것' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 분석 뼈대(7단계)는 같고 "비중"만 달라져요. AI4I 는 밀링머신(금속을 깎는 공작기계) 데이터예요.
#       측정값: 공기온도_K, 공정온도_K, 회전속도_rpm, 토크_Nm, 공구마모_min(공구를 쓴 누적 분)
#       제품타입: L/M/H(품질 등급). 숫자가 아니라 "종류"(범주형)라 평균을 못 내고 그룹 기준이 돼요.
#       고장여부: 정상 0 / 고장 1. 0/1 이라 평균이 곧 고장 비율이에요.
#       교재 설명 "공정온도는 공기온도보다 높고, 회전속도와 토크는 보통 반대로 움직인다"는 5-6 에서 숫자로 확인해요.
# 예시: 국어 성적표와 수학 성적표는 과목이 달라도 평균 내기, 최고점 찾기 순서는 같아요.
ai4i = pd.read_csv(ai4i_path, encoding="utf-8-sig")    # 두 번째 데이터를 읽어 ai4i 라 불러요
diff = pd.DataFrame({
    "SECOM 스타일": ["반도체 공정", "많음", "많음", "판정(-1/1)"],
    "AI4I 스타일": ["밀링머신", "적음", "없음", "제품타입(L/M/H)"],
}, index=["설비", "센서 수", "빈칸", "그룹 기준"])      # 두 데이터가 다른 점 표
print(diff)
print("SECOM 판정 값:", secom["판정"].unique(), "/ AI4I 고장여부 값:", ai4i["고장여부"].unique())   # 정답 열의 값 종류
# 화면:
#         SECOM 스타일     AI4I 스타일
#   설비       반도체 공정         밀링머신
#   센서 수         많음           적음
#   빈칸           많음           없음
#   그룹 기준  판정(-1/1)  제품타입(L/M/H)
#   SECOM 판정 값: [-1  1] / AI4I 고장여부 값: [0 1]
# 뜻: 빈칸이 없으니 전처리는 가볍게(5-3~5-4), 제품타입 그룹이 있으니 그룹 비교는 풍부하게(5-5) 해요.
#     0/1 이라 groupby(...).mean() 한 줄로 고장률이 나와요.

# ------------------------------------------------------------
# 5-2. 같은 흐름 반복하기  (함정 5: UID)
# ------------------------------------------------------------
print("\n--- " + '5-2. 같은 흐름 반복하기 (함정 5: UID)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 1-6, 4-1~4-4 코드를 그대로 반복해요. 파일 이름과 열 이름만 바뀌어요.
# 예시: 국어 성적표를 보던 방법 그대로 수학 성적표를 봐요.
print(ai4i.shape)                              # 크기
missing = ai4i.isna().sum()                    # 열마다 빈칸 수
print("빈칸 합계:", missing.sum())
print(ai4i["제품타입"].value_counts())         # 타입별 개수
# 화면:
#   (20, 8)
#   빈칸 합계: 0
#   제품타입
#   L    10
#   M     6
#   H     4
#   Name: count, dtype: int64

rate = ai4i.groupby("제품타입")["고장여부"].mean()    # 타입별 고장 비율 (0/1 의 평균 = 비율)
fail_count = ai4i.groupby("제품타입")["고장여부"].sum()   # 타입별 고장 건수
print(rate)
print(fail_count)
# 화면:
#   제품타입
#   H    0.5
#   L    0.2
#   M    0.0
#   Name: 고장여부, dtype: float64
#   제품타입
#   H    2
#   L    2
#   M    0
#   Name: 고장여부, dtype: int64
# 뜻: 검산 10 + 6 + 4 = 20, 고장 2 + 0 + 2 = 4건. H 가 제일 높지만 4대 중 2대라 우연일 수 있어요(4-2 와 같은 이야기).

# 함정 5: UID 는 줄 번호인데 숫자 열이라 상관표에 같이 들어가요.
numbers = ai4i.select_dtypes(include=np.number)       # 숫자 열만 (UID 도 들어와요)
corr_all = numbers.corr()
abs_all = corr_all["고장여부"].abs()                  # 부호 뗀 값
ranking_all = abs_all.sort_values(ascending=False)    # 큰 순서
print(ranking_all.round(3))
# 화면:
#   고장여부        1.000
#   공구마모_min    0.512
#   UID         0.260
#   공정온도_K      0.257
#   공기온도_K      0.242
#   회전속도_rpm    0.163
#   토크_Nm       0.014
#   Name: 고장여부, dtype: float64
# 조심: UID 가 2위로 들어왔지만 측정값이 아니라 줄 번호(시간 순서로 쌓였으니 "시간" 노릇)라 엉뚱한 결론이 돼요.

numbers = numbers.drop(columns="UID")                 # UID 를 뺀 숫자 표
ai4i_corr = numbers.corr()                            # UID 를 뺀 상관표 (5-6 부터 이걸 써요)
print(numbers.columns)
print(ai4i["UID"].head(3))                            # UID 가 어떤 값이었나
# 화면:
#   Index(['공기온도_K', '공정온도_K', '회전속도_rpm', '토크_Nm', '공구마모_min', '고장여부'], dtype='str')
#   0    1
#   1    2
#   2    3
#   Name: UID, dtype: int64
# 뜻: UID 는 1, 2, 3 으로 이어지는 줄 번호예요.

# [실습 ⑧] 공기온도_K 의 평균, 제품타입별 평균 회전속도_rpm, UID 를 뺀 상관표에서 공정온도_K 와 공기온도_K 가 만나는 칸을 구하세요.
# 힌트: 열 하나의 평균, groupby("제품타입")[열].mean(), 상관표는 ai4i_corr.loc[행 이름, 열 이름].
practice_air = ai4i["공기온도_K"].mean()                   # 공기온도 평균
print("공기온도 평균:", practice_air)
practice_rpm = ai4i.groupby("제품타입")["회전속도_rpm"].mean()   # 타입별 평균 회전속도
print(practice_rpm.round(1))
print("공정온도-공기온도 상관:", ai4i_corr.loc["공정온도_K", "공기온도_K"].round(3))   # 두 열이 만나는 칸
# 화면:
#   공기온도 평균: 302.95
#   제품타입
#   H    1512.5
#   L    1485.0
#   M    1633.3
#   Name: 회전속도_rpm, dtype: float64
#   공정온도-공기온도 상관: 0.998

# ------------------------------------------------------------
# 5-3. AI4I 이상한 값 찾기
# ------------------------------------------------------------
print("\n--- " + '5-3. AI4I 이상한 값 찾기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 측정값마다 IQR 이상치를 세고 "그중 고장이 몇 줄"인지 봐요. 3-4 처럼 for 로 훑어요. 찾아도 바로 지우지 않아요.
# 예시: 키 정상 범위 밖 친구가 몇 명이고 그중 몇 명이 감기에 걸렸는지 봐요.
measure_names = ["공기온도_K", "공정온도_K", "회전속도_rpm", "토크_Nm", "공구마모_min"]   # 훑을 측정값 5개
for name in measure_names:
    values = ai4i[name]
    lower_quarter = values.quantile(0.25)
    upper_quarter = values.quantile(0.75)
    middle_width = upper_quarter - lower_quarter
    is_outlier = (values < lower_quarter - 1.5 * middle_width) | (values > upper_quarter + 1.5 * middle_width)
    failures_in = ai4i.loc[is_outlier, "고장여부"].sum()      # 이상치 줄의 고장여부 합 = 고장 건수 (0/1 이라서)
    print(name, "이상치", is_outlier.sum(), "개 / 그중 고장", failures_in)
# 화면:
#   공기온도_K 이상치 0 개 / 그중 고장 0
#   공정온도_K 이상치 0 개 / 그중 고장 0
#   회전속도_rpm 이상치 1 개 / 그중 고장 0
#   토크_Nm 이상치 1 개 / 그중 고장 0
#   공구마모_min 이상치 0 개 / 그중 고장 0
# 뜻: SECOM sensor_05 는 이상치 안에 불량이 다 있었는데 여기는 정반대예요. 같은 IQR 코드라도 판단은 데이터마다 달라요.

torque = ai4i["토크_Nm"]                               # 토크의 IQR (3-4 와 같아요)
torque_q1 = torque.quantile(0.25)
torque_q3 = torque.quantile(0.75)
torque_width = torque_q3 - torque_q1
torque_mask = (torque < torque_q1 - 1.5 * torque_width) | (torque > torque_q3 + 1.5 * torque_width)
rate_out = ai4i.loc[torque_mask, "고장여부"].mean()    # 이상치 줄의 고장률
rate_in = ai4i.loc[~torque_mask, "고장여부"].mean()    # ~ = 뒤집기: 이상치가 아닌 줄의 고장률
print("이상치 줄의 고장률:", rate_out, "/ 나머지 줄의 고장률:", rate_in.round(3))
# 화면: 이상치 줄의 고장률: 0.0 / 나머지 줄의 고장률: 0.211
# 뜻: "이상치 = 고장 신호"라는 증거가 없어요. 그렇다고 오류라고 지우기엔 1줄뿐이고 말이 되는 값이라 그대로 둬요.

# ------------------------------------------------------------
# 5-4. 중복, 글자 열, 저장  (함정 6: 글자 열에 mean)
# ------------------------------------------------------------
print("\n--- " + '5-4. 중복, 글자 열, 저장 (함정 6: 글자 열에 mean)' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 중복을 확인하고, 글자 열(제품타입)이 섞인 표의 평균 함정을 보고, 정제본을 저장해요(중복 0 이어도 순서를 지키는 습관).
# 예시: 반 친구들의 "이름" 칸으로는 평균을 못 내요. 숫자 칸으로만 내요.
print("중복 줄 수:", ai4i.duplicated().sum())
print("제품타입 자료형:", ai4i["제품타입"].dtype)          # 글자
means = ai4i.mean(numeric_only=True)                       # 숫자 열만 평균 (2-3 의 numeric_only 와 같아요)
print(means.round(1))
# 화면:
#   중복 줄 수: 0
#   제품타입 자료형: str
#   UID           10.5
#   공기온도_K       303.0
#   공정온도_K       313.0
#   회전속도_rpm    1535.0
#   토크_Nm         42.2
#   공구마모_min     127.8
#   고장여부           0.2
#   dtype: float64
# 뜻: 숫자 열 7개(UID 포함)의 평균만 나왔어요. (pandas 2.x 는 자료형이 object 로 나와요)
# 조심: ai4i.mean() 은 에러예요.
#   에러: TypeError: Cannot perform reduction 'mean' with string dtype
#   왜: 제품타입(L, M, H)은 글자라 평균을 못 내요. 2-3 의 median() 과 같은 에러예요.
#   맞는 코드: ai4i.mean(numeric_only=True)

ai4i_clean = ai4i.drop_duplicates()                                          # 중복이 0 이라 그대로지만 순서를 지켜요
ai4i_clean_path = os.path.join(out_folder, "06_AI4I_정제완료.csv")
ai4i_clean.to_csv(ai4i_clean_path, index=False, encoding="utf-8-sig")        # 3-3 과 같은 방법으로 저장
print("저장했어요:", os.path.basename(ai4i_clean_path), ai4i_clean.shape)
# 화면: 저장했어요: 06_AI4I_정제완료.csv (20, 8)

# ------------------------------------------------------------
# 5-5. 제품타입별로 묶어 비교하기
# ------------------------------------------------------------
print("\n--- " + '5-5. 제품타입별로 묶어 비교하기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 제품타입(L/M/H)으로 묶어 측정값 평균과 고장률을 한 표로 비교해요. 4-2(판정으로 묶기)와 같은 방식이에요.
# 예시: 1반, 2반, 3반으로 묶어 반마다 평균 점수와 합격률을 한 표에 적어요.
columns_to_see = ["공정온도_K", "회전속도_rpm", "토크_Nm", "공구마모_min", "고장여부"]   # 평균을 볼 열
group_mean = ai4i_clean.groupby("제품타입")[columns_to_see].mean()           # 타입별 평균
group_mean = group_mean.rename(columns={"고장여부": "고장률"})               # 이름 바꾸기 (0/1 의 평균이라 "고장률")
print(group_mean.round(3))
# 화면:
#          공정온도_K  회전속도_rpm  토크_Nm  공구마모_min  고장률
#   제품타입
#   H     313.250  1512.500   47.5   155.000  0.5
#   L     312.700  1485.000   41.1   125.000  0.2
#   M     313.333  1633.333   40.5   114.167  0.0

group_mean["대수"] = ai4i_clean["제품타입"].value_counts()                   # "대수" 칸을 새로 만들어 타입별 개수
group_mean["고장대수"] = ai4i_clean.groupby("제품타입")["고장여부"].sum()    # 타입별 고장 건수
sorted_table = group_mean.sort_values("고장률", ascending=False)             # 고장률 높은 순
print(sorted_table.round(3))
# 화면:
#          공정온도_K  회전속도_rpm  토크_Nm  공구마모_min  고장률  대수  고장대수
#   제품타입
#   H     313.250  1512.500   47.5   155.000  0.5   4     2
#   L     312.700  1485.000   41.1   125.000  0.2  10     2
#   M     313.333  1633.333   40.5   114.167  0.0   6     0
# 뜻: 고장률은 H > L > M 이고 공구마모 평균도 H(155분)가 가장 길어요. 대수를 붙인 이유는 0.5 가 "4대 중 2대"임을 보여 주려는 거예요
#     (비율만 적으면 표본 크기가 가려져요, 함정 3). "H 는 공구를 오래 쓴 채 가공되고 고장률도 높다" 정도가 단서예요.

# ------------------------------------------------------------
# 5-6. AI4I 상관 순위, 교재 설명 확인
# ------------------------------------------------------------
print("\n--- " + '5-6. AI4I 상관 순위, 교재 설명 확인' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 고장여부와의 상관을 숫자로 봐요. AI4I 는 공구마모, 토크처럼 이름이 분명해서 발견을 현실 언어로 풀 수 있어요.
# 예시: "공부 시간과 점수는 같이 움직이나?"처럼 이름이 분명하면 바로 이해돼요.
fail_corr = ai4i_corr["고장여부"].drop("고장여부")     # 자기 자신(1.0)을 미리 빼요 (4-4 함정을 피해요)
abs_values = fail_corr.abs()                           # 부호 떼기
ai_ranking = abs_values.sort_values(ascending=False)   # 큰 순서
ai_best = ai_ranking.index[0]                          # 자기 자신을 뺐으니 번호 0 이 1위
print(ai_ranking.round(3))
print("1위:", ai_best)
# 화면:
#   공구마모_min    0.512
#   공정온도_K      0.257
#   공기온도_K      0.242
#   회전속도_rpm    0.163
#   토크_Nm       0.014
#   Name: 고장여부, dtype: float64
#   1위: 공구마모_min
# 뜻: 공구마모_min 이 2위의 두 배쯤이에요. "공구를 오래 쓸수록 고장과 같이 움직인다"예요. 그래도 인과는 현장 지식으로 확인할 일이에요.

air_process = ai4i_corr.loc["공기온도_K", "공정온도_K"].round(3)   # 상관표에서 두 열이 만나는 칸
rpm_torque = ai4i_corr.loc["회전속도_rpm", "토크_Nm"].round(3)
gap = ai4i["공정온도_K"] - ai4i["공기온도_K"]                      # 줄마다 공정온도 - 공기온도
print("공기온도 - 공정온도 상관:", air_process)
print("회전속도 - 토크 상관:", rpm_torque)
print("공정온도 - 공기온도 차이: 평균", gap.mean().round(2), "/ 가장 작을 때", gap.min())
# 화면:
#   공기온도 - 공정온도 상관: 0.998
#   회전속도 - 토크 상관: -0.264
#   공정온도 - 공기온도 차이: 평균 10.05 / 가장 작을 때 10
# 뜻: 공정온도가 평균 10 K 높고 가장 작을 때도 10 K 높아요(교재 "더 높다" 맞음). 회전속도와 토크는 -0.264 로 약하게 반대 방향이에요(방향은 교재와 같아요).
#     20줄뿐이라 강하게 믿진 않아요. 교재 설명과 내 숫자가 다르면 내 숫자를 믿고 리포트에 적어요.

# ------------------------------------------------------------
# 5-7. AI4I heatmap 과 박스 그림
# ------------------------------------------------------------
print("\n--- " + '5-7. AI4I heatmap 과 박스 그림' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 상관표를 숫자 heatmap 으로 저장하고, 공구마모와 고장의 관계를 "고장여부별 박스플롯"으로 봐요.
# 예시: 합격 그룹과 불합격 그룹의 공부 시간 상자를 비교하는 것과 같아요.
plt.figure(figsize=(8, 6))
sns.heatmap(ai4i_corr, cmap="coolwarm", center=0, annot=True, fmt=".2f")   # 4-7 과 같고 상관표만 ai4i_corr
plt.title("AI4I 측정값 상관 heatmap")
ai4i_heatmap_path = os.path.join(out_folder, "06_AI4I_상관_heatmap.png")
plt.savefig(ai4i_heatmap_path, dpi=120)                                    # savefig 먼저
plt.show()
# 그림: 6x6 색 표예요. 공기온도_K 와 공정온도_K 칸이 1.00 으로 진한 빨강, 고장여부 줄에서는 공구마모_min 칸(0.51)이 가장 진해요.

plt.figure(figsize=(6, 4))
sns.boxplot(data=ai4i_clean, x="고장여부", y="공구마모_min")               # 고장여부(0 정상 / 1 고장)별 공구마모 상자
plt.title("고장여부별 공구마모 (0 정상 / 1 고장)")
plt.show()
# 그림: 상자 둘이에요. 고장(1) 상자가 정상(0) 상자보다 확 위(대략 185~215 분)에 있고, 정상(0)은 55~160 분으로 넓어요.

# ------------------------------------------------------------
# 5-8. 공구마모 기준 정하기
# ------------------------------------------------------------
print("\n--- " + '5-8. 공구마모 기준 정하기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 결론에 "공구마모가 일정 수준을 넘으면 교체"를 쓰려면 "일정 수준"을 숫자로 정해야 해요.
#       기준은 사람이 고르는 것이라 하나만 보지 말고 몇 개를 바꿔 가며 봐요.
# 예시: "몇 시간 이상 공부한 학생의 합격률"을 4, 5, 6시간 기준으로 각각 구해 알맞은 기준을 골라요.
fail_wear = ai4i_clean.loc[ai4i_clean["고장여부"] == 1, "공구마모_min"]   # 고장 난 줄의 공구마모 값들
print("고장 난 줄의 공구마모 중앙값:", fail_wear.median())
for cut in [150, 180, 200, 220]:                                          # 기준 숫자를 하나씩 꺼내 cut 에 넣고 반복
    over = ai4i_clean["공구마모_min"] >= cut                              # 기준 이상이면 True
    over_rate = ai4i_clean.loc[over, "고장여부"].mean().round(3)          # 기준 이상 줄의 고장률
    under_rate = ai4i_clean.loc[~over, "고장여부"].mean().round(3)        # ~over = 기준 미만
    print("기준", cut, "분: 이상", over.sum(), "대 고장률", over_rate, "/ 미만 고장률", under_rate)
# 화면:
#   고장 난 줄의 공구마모 중앙값: 205.0
#   기준 150 분: 이상 9 대 고장률 0.333 / 미만 고장률 0.091
#   기준 180 분: 이상 6 대 고장률 0.5 / 미만 고장률 0.071
#   기준 200 분: 이상 4 대 고장률 0.75 / 미만 고장률 0.062
#   기준 220 분: 이상 2 대 고장률 0.5 / 미만 고장률 0.167
# 뜻: 기준을 낮추면 교체 대상이 너무 많고(150분이면 20대 중 9대), 올리면 고장을 놓쳐요(220분이면 고장 4건 중 1건만 잡아요).
#     200분은 고장 줄 중앙값(205분) 근처의 둥근 숫자이고 이상 4대 중 3대가 고장이라 골랐어요. 다만 사람이 고른 기준이고,
#     현장에서는 공구 값과 정지 비용을 같이 따져요. 이 한 줄이 리포트의 결론을 바꿔요.

# ------------------------------------------------------------
# 5-9. AI4I 분석 리포트
# ------------------------------------------------------------
print("\n--- " + '5-9. AI4I 분석 리포트' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 4-8 과 같은 4단 구조로 써요. 달라지는 건 내용뿐이에요(전처리가 짧아지고, 발견에 제품타입이 들어오고,
#       결론의 행동이 "센서 점검"에서 "공구 교체 주기"로 바뀌어요).
# 예시: 같은 양식의 일기장에 오늘은 국어, 내일은 수학 이야기를 쓰는 것과 같아요.
cut = 200                                                              # 5-8 에서 고른 기준
worst_type = group_mean["고장률"].idxmax()                             # idxmax: 가장 큰 값의 이름(고장률 최고 타입)
worst_rate = group_mean.loc[worst_type, "고장률"]
worst_fail = group_mean.loc[worst_type, "고장대수"]
worst_count = group_mean.loc[worst_type, "대수"]
over = ai4i_clean["공구마모_min"] >= cut
over_rate = ai4i_clean.loc[over, "고장여부"].mean()
under_rate = ai4i_clean.loc[~over, "고장여부"].mean()
wear_times = (over_rate / under_rate).round(1)                         # 기준 이상 고장률이 미만의 몇 배인지
total_fail = ai4i_clean["고장여부"].sum()
print(worst_type, worst_rate, worst_fail, worst_count, wear_times, total_fail)
# 화면: H 0.5 2 4 12.0 4

ai_overview = f"밀링머신 데이터 {len(ai4i)}행 {ai4i.shape[1]}열. 목적: 고장과 관련이 큰 측정값과 제품타입 찾기"
ai_preprocess = (f"결측 0, 중복 {len(ai4i) - len(ai4i_clean)}줄이라 지운 것 없음. "
                 f"토크 이상치 {torque_mask.sum()}개는 고장이 없고 값이 말이 되어 보존. "
                 f"UID(줄 번호)는 상관에서 제외, 제품타입은 글자 열이라 평균에서 제외")
ai_found = (f"고장률 최고 타입 {worst_type}({worst_rate}, {worst_count}대 중 {worst_fail}대). "
            f"고장여부와 상관 1위 {ai_best}({ai_ranking[ai_best].round(3)}). "
            f"공구마모 {cut}분 이상 고장률은 미만의 약 {wear_times}배. 고장 {total_fail}건뿐이라 해석 주의")
ai_conclusion = (f"공구마모 {cut}분을 넘기 전에 공구를 교체하도록 점검 주기 설정. "
                 f"고장률과 공구마모 평균이 가장 높은 {worst_type} 타입 라인부터 우선 적용")
ai4i_report = [ai_overview, ai_preprocess, ai_found, ai_conclusion]
for title, text in zip(["1. 개요", "2. 전처리", "3. 발견", "4. 결론"], ai4i_report):
    print(title)
    print("   ", text)
# 화면:
#   1. 개요
#       밀링머신 데이터 20행 8열. 목적: 고장과 관련이 큰 측정값과 제품타입 찾기
#   2. 전처리
#       결측 0, 중복 0줄이라 지운 것 없음. 토크 이상치 1개는 고장이 없고 값이 말이 되어 보존. UID(줄 번호)는 상관에서 제외, 제품타입은 글자 열이라 평균에서 제외
#   3. 발견
#       고장률 최고 타입 H(0.5, 4대 중 2대). 고장여부와 상관 1위 공구마모_min(0.512). 공구마모 200분 이상 고장률은 미만의 약 12.0배. 고장 4건뿐이라 해석 주의
#   4. 결론
#       공구마모 200분을 넘기 전에 공구를 교체하도록 점검 주기 설정. 고장률과 공구마모 평균이 가장 높은 H 타입 라인부터 우선 적용

ai4i_report_path = os.path.join(out_folder, "06_AI4I_리포트.txt")
with open(ai4i_report_path, "w", encoding="utf-8") as file:     # 4-8 과 같은 방법으로 파일에 써요
    file.write("AI4I 스타일 밀링머신 데이터 분석 리포트\n\n")
    file.write("1. 개요\n   " + ai_overview + "\n\n")
    file.write("2. 전처리\n   " + ai_preprocess + "\n\n")
    file.write("3. 발견\n   " + ai_found + "\n\n")
    file.write("4. 결론\n   " + ai_conclusion + "\n")
print("저장했어요:", os.path.basename(ai4i_report_path))
# 화면: 저장했어요: 06_AI4I_리포트.txt
# 뜻: 결론에 사실(공구마모 상관 1위, 200분 이상 고장률 배수)과 행동(교체 주기 설정, H 라인부터)이 같이 있는지 확인해요.

# ------------------------------------------------------------
# 5-10. 두 분석 비교하고 공유하기
# ------------------------------------------------------------
print("\n--- " + '5-10. 두 분석 비교하고 공유하기' + " " + "-" * 20)  # (터미널 구분선)
# 무엇: 마지막 활동 셋. 비교(두 리포트를 나란히), 정리(같은 점·다른 점 한 줄씩), 공유(저장한 파일을 옆 사람에게 보여 주고 발견을 주고받기).
# 예시: 국어 일기와 수학 일기를 나란히 놓고 "양식은 같고 내용은 다르네"라고 정리해요.
same_diff = pd.DataFrame({
    "같았던 것": ["7단계 동일", "절차 동일", "방식 동일", "4단 구조 동일"],
    "달랐던 것": ["없음", "빈칸 비중 (SECOM 12칸 / AI4I 0칸)", "판정(-1/1) vs 제품타입(L/M/H)", "내용 (센서 점검 / 공구 교체)"],
}, index=["흐름", "전처리", "그룹 비교", "리포트"])               # 같은 점·다른 점 표
print(same_diff)
missing_cells = secom.isna().sum()                                 # 손으로 적은 숫자(빈칸 12칸)는 이렇게 다시 세어 검산해요
print("검산 - SECOM 원본 빈칸 수:", missing_cells.sum())
# 화면:
#             같았던 것                        달랐던 것
#   흐름       7단계 동일                           없음
#   전처리       절차 동일  빈칸 비중 (SECOM 12칸 / AI4I 0칸)
#   그룹 비교     방식 동일      판정(-1/1) vs 제품타입(L/M/H)
#   리포트    4단 구조 동일           내용 (센서 점검 / 공구 교체)
#   검산 - SECOM 원본 빈칸 수: 12
# 뜻: 뼈대는 같고 살만 달라졌어요.

compare = pd.DataFrame({"SECOM": secom_report, "AI4I": ai4i_report}, index=["개요", "전처리", "발견", "결론"])   # 두 리포트를 나란히
compare_path = os.path.join(out_folder, "06_리포트_비교.csv")
compare.to_csv(compare_path, encoding="utf-8-sig")                 # CSV 로 저장하면 엑셀로 열어 공유할 수 있어요
print("저장했어요:", os.path.basename(compare_path), compare.shape)
# 화면: 저장했어요: 06_리포트_비교.csv (4, 2)

files = os.listdir(out_folder)         # outputs 폴더 안의 파일 이름들
for name in sorted(files):             # 가나다·ABC 순으로 하나씩
    print(name)
# 화면:
#   06_AI4I_리포트.txt
#   06_AI4I_상관_heatmap.png
#   06_AI4I_정제완료.csv
#   06_SECOM_리포트.txt
#   06_SECOM_상관_heatmap.png
#   06_SECOM_정제완료.csv
#   06_리포트_비교.csv
# 뜻: 파일 7개(정제 CSV 둘, 리포트 txt 둘, 그림 둘, 비교표 하나)예요. 비교표를 엑셀로 열어 옆 사람 것과 "같은 데이터로 다른 결론을 냈는지" 이야기해 보세요.

# ▶ 5단계 기억: 데이터가 바뀌어도 7단계 뼈대와 4단 리포트는 같고 내용만 달라요. 줄 번호(UID)는 상관에서 빼고, 글자 열이 섞이면 numeric_only=True, 기준 숫자는 바꿔 가며 보고 대수를 꼭 같이 붙여요.


# ============================================================
# 따라 해 보기 (먼저 스스로 해 보세요)
# ============================================================
# 문제 1. 정제본 df 에서 sensor_01 이 85보다 큰 줄이 몇 줄인지 세어 보세요.
tall_rows = df[df["sensor_01"] > 85]       # 조건이 True 인 줄만 고르기
tall_count = len(tall_rows)                # 줄 수
print(tall_count)
# 화면: 7

# 문제 2. 정제본 ai4i_clean 에서 제품타입별 평균 토크를 구해 보세요.
average_torque = ai4i_clean.groupby("제품타입")["토크_Nm"].mean()   # 타입별 토크 평균
print(average_torque)
# 화면:
#   제품타입
#   H    47.5
#   L    41.1
#   M    40.5
#   Name: 토크_Nm, dtype: float64

# ------------------------------------------------------------
# 한눈에 보기: 함정 여섯 (모두 에러 없이 끝까지 돌지만 6번만 에러가 나서 눈에 띄어요)
# ------------------------------------------------------------
#   1. 중앙값으로 채우면 표준편차가 줄어 보여요            (2-2)
#   2. 센서 하나만 보면 이상치 0개. 전체를 훑으면 불량이 숨어 있어요 (3-4, 3-5)
#   3. 불량 3줄, 고장 4건 같은 작은 그룹의 차이는 우연일 수 있어요   (4-2, 5-2, 5-5)
#   4. 상관 1위는 늘 자기 자신. 그리고 상관은 인과가 아니에요     (4-3, 4-4)
#   5. 숫자라고 다 측정값은 아니에요 (UID 줄 번호)                 (5-2)
#   6. 글자 열이 섞인 표에 mean(), median() → numeric_only=True   (2-3, 5-4)
# 이 파일에서 하지 않은 것: 예측 모델 만들기, 측정시각으로 시간 흐름 보기, 상관이 원인인지 확인하기.
#   30%, 1.5배, 200분 같은 기준은 처음 배울 때의 기준점이에요. 바꿔 가며 결과가 얼마나 흔들리는지 보는 게 다음 연습이에요.
