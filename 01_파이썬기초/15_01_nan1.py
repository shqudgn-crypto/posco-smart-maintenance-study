import pandas as pd

F_PROC = 'data/15_사출성형_공정.csv'
F_LOG = 'data/15_사출성형_로그.csv'

df = pd.read_csv(F_PROC)
log_raw = pd.read_csv(F_LOG)

# 결측 처리
# - 종류: NaN, None, NA, NaT
# ㄴ 표현은 달라도 isna()로 결측 여부 확인 가능

s = pd.Series([10, None, 20])
print(s.mean())                 # 15.0 -> NaN 값이 있다고 해서 계산이 멈춘다X (10+20)/2
print(s + 1)                    # 11.0, NaN, 21.0

num = 1
print("=" *3,f"실습 {num}","=" *3)
# print(log_raw.shape)        # (16, 7)
# print(log_raw.isna().sum())
# # 측정시각     0
# # 사출기      1
# # 배럴온도     2
# # 사출압력     1
# # 스크루속도    1
# # 누적샷      0
# # 불량여부     0
# print(int(log_raw["사출압력"].eq(0).sum()))         # 2
# print(int(log_raw["스크루속도"].eq(-999).sum()))    # 2
# print(int(log_raw["배럴온도"].eq(999).sum()))       # 1

num = 2
print("=" *3,f"실습 {num}","=" *3)
# print(df.shape)
# print(df.head(3).to_string(index=False))
# print(df.info)
# print(df['최대사출속도'].describe())

num = 3
print("=" *3,f"실습 {num}","=" *3)
log_raw
partial = pd.read_csv(F_LOG, na_values={
    '배럴온도': [999], '스크루속도': [-999]})
normalized = pd.read_csv(F_LOG, na_values={
    '배럴온도': [999], '스크루속도': [-999], '사출압력': [0]})

print(int(log_raw.isna().sum().sum()),        
      int(partial.isna().sum().sum()),
      int(normalized.isna().sum().sum()))

num = 4
print("=" *3,f"실습 {num}","=" *3)
count = df.isna().sum()
ratio_pct = count / len(df) * 100
summary = pd.DataFrame({'결측개수': count, '결측률_%': ratio_pct})
missung_summart = summary.loc[summary['결측개수'] > 0 ].copy()
print(missung_summart.round(1).to_string())
print(len(missung_summart))

num = 5
print("=" *3,f"실습 {num}","=" *3)
print(
    ratio_pct.sort_values(
        ascending=False,
        kind="stable"         # 결측률이 같을 때 기존 순서를 유지하도록
    ).head(3)
)
row_missing = df.isna().sum(axis=1)
print(int((row_missing == 0).sum()),
      int((row_missing > 0).sum()))       # 76 174
many_missing = df.loc[row_missing >= 5]     # 결측이 다섯 칸 이상 있는지 
print(many_missing.shape)     # (27, 22)


num = 6
print("=" *3,f"실습 {num}","=" *3)
cols = ["최대사출속도", "감압시간"]

print(df[cols].isna().sum())
# 최대사출속도    109
# 감압시간      109
print(df[cols].isna().head(10))

missing_a = df["최대사출속도"].isna()
missing_b = df["감압시간"].isna()

both_missing = missing_a & missing_b

print(int(both_missing.sum()))    # 109
print(round(both_missing.mean() * 100, 1))      # 43.6