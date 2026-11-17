import pandas as pd

# 기본 세팅
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
pd.options.display.float_format = '{:.2f}'.format

# 데이터 로드 (요청하신 경로 기준)
F_PROC = 'data/15_사출성형_공정.csv'
F_LOG = 'data/15_사출성형_로그.csv'

df = pd.read_csv(F_PROC)
log_raw = pd.read_csv(F_LOG)


# ----------------------------------------------------------------
# 실습 1. 주조 데이터 구조·분포 살펴보기
# ----------------------------------------------------------------
print("=== [실습 1] 데이터 구조 진단 ===")
print(df.head()) # 터미널 환경이므로 display() 대신 print() 사용
print(f"데이터 크기 (행, 열): {df.shape}")
print(f"컬럼 목록: {df.columns.tolist()}")
df.info()


# ----------------------------------------------------------------
# 실습 2. 한 컬럼의 최소·최대·범위
# ----------------------------------------------------------------
print("\n=== [실습 2] 최소·최대·범위 ===")
target_col = df.select_dtypes(include=['number']).columns[0]
col_min = df[target_col].min()
col_max = df[target_col].max()
col_range = col_max - col_min

print(f"[{target_col}] 최소: {col_min}")
print(f"[{target_col}] 최대: {col_max}")
print(f"[{target_col}] 범위: {col_range}")


# ----------------------------------------------------------------
# 실습 3. 정렬해서 이상치 후보 찾기
# ----------------------------------------------------------------
print("\n=== [실습 3] 정렬을 통한 이상치 후보 탐색 ===")
time_col = [c for c in df.columns if '시간' in c or '타임' in c or 'cycle' in c.lower()]
time_col = time_col[0] if time_col else df.select_dtypes(include=['number']).columns[1]

df_sorted = df.sort_values(by=time_col, ascending=False)
print(df_sorted[[time_col]].head(10))


# ----------------------------------------------------------------
# 실습 4. 평균·중앙값으로 이상치 영향 확인
# ----------------------------------------------------------------
print("\n=== [실습 4] 평균 vs 중앙값 비교 및 정상 상태 확인 ===")
total_mean = df[time_col].mean()
total_median = df[time_col].median()
print(f"전체 평균: {total_mean:.2f} | 전체 중앙값: {total_median:.2f}")

status_col = [c for c in df.columns if '상태' in c or 'status' in c.lower()]
if status_col:
    normal_df = df[df[status_col[0]] == '정상']
    normal_mean = normal_df[time_col].mean()
    print(f"정상 상태만 필터링한 평균: {normal_mean:.2f}")


# ----------------------------------------------------------------
# 실습 5. quantile로 Q1, Q2, Q3 사분위수 구하기
# ----------------------------------------------------------------
print("\n=== [실습 5] 사분위수(Quantile) 확인 ===")
q1 = df[target_col].quantile(0.25)
q2 = df[target_col].quantile(0.50)
q3 = df[target_col].quantile(0.75)
median_val = df[target_col].median()

print(f"Q1 (25%): {q1}")
print(f"Q2 (50%): {q2}")
print(f"Q3 (75%): {q3}")
print(f"Q2와 중앙값 일치 여부: {q2 == median_val}")


# ----------------------------------------------------------------
# 실습 6. describe로 격차 큰 컬럼 찾기
# ----------------------------------------------------------------
print("\n=== [실습 6] 요약 통계(describe) 및 평균-중앙값 격차 분석 ===")
desc = df.describe().T
desc['평균_중앙값_격차'] = (desc['mean'] - desc['50%']).abs()
desc_sorted = desc.sort_values(by='평균_중앙값_격차', ascending=False)
print(desc_sorted[['mean', '50%', '평균_중앙값_격차']])


# ----------------------------------------------------------------
# 실습 7. 여러 컬럼의 가운데 절반 폭(IQR) 비교
# ----------------------------------------------------------------
print("\n=== [실습 7] 컬럼별 가운데 절반 폭(IQR = Q3 - Q1) 비교 ===")
num_cols = df.select_dtypes(include=['number']).columns[:3].tolist()
quartiles = df[num_cols].quantile([0.25, 0.75])
print(quartiles)

iqr = quartiles.loc[0.75] - quartiles.loc[0.25]
print("\n[컬럼별 IQR 결과]")
print(iqr.sort_values())