# 기초문제 (01~11단원 복습)

지금까지 배운 01~11단원(교재 10~19단원)을 **아주 쉬운 문제**로 다시 손에 익히려고 만든 폴더입니다.
한 문제에 코드 1~3줄, 개념 하나만 씁니다.

## 파일

| 단원 | 문제 파일 | 다루는 것 |
|---|---|---|
| 01 | 01_데이터분석_기초문제.py | 변수·리스트·for·if·딕셔너리, csv.reader |
| 02 | 02_NumPy배열_기초문제.py | np.array, arange, shape, 인덱싱, 불리언 인덱싱 |
| 03 | 03_NumPy이상탐지_기초문제.py | nan과 nanmean, isnan, Z-score, diff |
| 04 | 04_Pandas구조_기초문제.py | DataFrame, shape·columns, value_counts, read_csv |
| 05 | 05_Pandas고르기_기초문제.py | loc·iloc, 조건 고르기(&), sort_values, merge |
| 06 | 06_그룹집계_기초문제.py | groupby, agg, crosstab, pd.cut, corr |
| 07 | 07_결측치_기초문제.py | isna().sum(), dropna, fillna, na_values |
| 08 | 08_이상치_중복_기초문제.py | quantile·IQR, clip, duplicated, drop_duplicates |
| 09 | 09_시각화_기초문제.py | plot·bar·hist·scatter, 제목·축 이름 |
| 10 | 10_시각화_리포트_기초문제.py | boxplot, subplots, 히트맵, seaborn boxplot |
| 11 | 11_종합_기초문제.py | 읽기 → 빈 칸 → 채우기 → 평균 → 그래프 한 바퀴 |

정답은 `정답/` 폴더에 같은 이름 + `_정답.py`로 있습니다.

## 푸는 법

1. 문제 파일을 열고 `# 여기에 코드` 자리에 답을 씁니다.
2. 실행해서 `# [예상 결과]`와 내 화면을 비교합니다.
3. 막히면 `# [힌트]` 한 줄, 그래도 막히면 `정답/` 파일을 봅니다.

- 단원마다 8문제. 문제 1~6은 작은 예제 표, 7~8은 레포 `data/`의 실제 csv입니다.
- 문제 파일은 그대로 실행해도 에러 없이 문제 번호만 찍힙니다.
- 그래프 문제는 창이 뜨면 닫아야 다음 문제로 넘어갑니다.

## 전제

- 레포 루트(`data_byeonghu`)에서 실행해도, 이 폴더에서 실행해도 `dp()`가 `data/` 폴더를 찾아 줍니다.
- 필요한 라이브러리: numpy, pandas, matplotlib, seaborn (10단원 마지막 문제만 seaborn).
- 각 단원보다 뒤에 배우는 개념은 쓰지 않았습니다.

## 주의

- 정답 출력은 pandas 3.1 / numpy 2.5 기준으로 [예상 결과]와 한 글자씩 맞춰 확인했습니다. 버전이 크게 다르면 표 출력 모양(빈칸·소수 자리)이 조금 다를 수 있습니다.
