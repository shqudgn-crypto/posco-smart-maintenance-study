# =============================================
# 04 단원(교재 17단원). 시각화 - Matplotlib 기초
#   17-1 선 그래프와 그래프 완성 / 17-2 분포·범주·관계 시각화
# =============================================
# 오늘 처음으로 결과가 그림으로 나옵니다. 목표는 예쁜 그림이 아니라
# 숫자표로 안 보이던 걸 그림에서 찾고, 찾은 걸 숫자로 다시 확인하는 것입니다.
#
# 교재 데이터(설비센서_샘플, secom_샘플)는 data 폴더에 없어서 같은 모양의 열처리 데이터로 바꿔 씁니다.
#   교재 설비명(A·B·C호기) -> 배치(로트A·B·C)     교재 진동 -> OP값
#   교재 상태(정상·점검)   -> 상태(정상·승온)      교재 SECOM -> 17_열처리_공정.csv
#
# plt.show() 를 만나면 그래프 창이 뜨고 실행이 멈춥니다. 창을 닫아야 다음 줄로 갑니다.

import os

import matplotlib.pyplot as plt  # 그래프 도구. 관례상 plt
import pandas as pd
from matplotlib import font_manager  # 이 컴퓨터에 깔린 글꼴 목록


def dp(name):
    """
    실행 위치가 어디든 data 폴더를 찾아주는 작은 도우미 함수

    "data/17_열처리.csv" 지금 있는 폴더 아래의 data를 뜻함.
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


HEAT = dp("17_열처리.csv")  # 44행 6열 · 오늘 주 데이터
PROC = dp("17_열처리_공정.csv")  # 120행 8열 · 빈 칸이 섞인 긴 기록 (리포트용)

# 그림을 저장할 폴더 - 03 단원처럼 이 파일 옆 outputs 밑에 만듭니다.
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "04_Matplotlib_시각화")
OUT_SHOW = "outputs/04_Matplotlib_시각화"  # 화면에 찍을 짧은 이름
os.makedirs(OUT, exist_ok=True)

# 한글 글꼴 - 후보 중 이 컴퓨터에 있는 첫 번째를 씁니다. dp() 가 폴더 후보를 도는 것과 같은 방식.
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False  # 음수의 빼기 기호가 깨지는 것 방지

df = pd.read_csv(HEAT, encoding="utf-8-sig")
proc = pd.read_csv(PROC, encoding="utf-8-sig")
lot_a = df[df["배치"] == "로트A"]  # 배치 하나씩만 골라 둡니다. 계속 씁니다
lot_b = df[df["배치"] == "로트B"]
lot_c = df[df["배치"] == "로트C"]


# =============================================
# 0. 오늘 쓰는 표 - 그리기 전에 생김새부터
# =============================================
# 어떤 그래프를 그릴지는 "이 열이 어떻게 생겼나"로 정합니다. 그래서 먼저 봅니다.
print("=" * 60)
print("[0] 오늘 쓰는 표 두 개")
print("    열처리 로그:", df.shape, "/ 공정 로그:", proc.shape)
print("    열 이름:", list(df.columns))
print("    배치별:", df["배치"].value_counts().to_dict())
print("    상태별:", df["상태"].value_counts().to_dict())
print("    자료형:", dict(df.dtypes.astype(str)))

# 열의 성격이 곧 그래프 고르는 기준입니다.
#   측정시각(10분 간격) -> 선의 가로축 / 배치(범주) -> 막대 / 온도 -> 히스토그램 / 온도+OP값 -> 산점도
# 범주 = 로트A·로트B 처럼 몇 가지로 딱 떨어지는 글자 값. 평균을 낼 수 없는 값입니다.


# =============================================
# 1. 왜 그래프로 보나 - 숫자표는 '언제'를 말해 주지 않습니다
# =============================================
# 상황) 배치 셋의 온도를 표로 요약했습니다. 어느 배치에 무슨 일이 있었을까요?
print("=" * 60)
print("[1] 배치별 온도 요약표")
print(df.groupby("배치")["온도"].agg(["min", "max", "mean"]).round(2).to_string())

# 평균은 셋 다 858~860 으로 비슷합니다. 그런데 로트A 최소는 852.1 까지 내려갔습니다.
# 무슨 일이 있었다는 건 알겠는데 '언제' 일어났는지는 이 표로 모릅니다.

print()
print("[1-1] 숫자 7개로 느껴 보기 (손으로 만든 값)")
week_temp = [852, 854, 857, 859, 861, 864, 868]
print("    온도:", week_temp, "/ 마지막 - 처음 =", week_temp[-1] - week_temp[0], "도")

# 숫자로 나열하면 값 하나하나만, 선으로 그리면 "계속 오른다, 문제 아닐까?"가 한눈에 보입니다.
# 사람 눈은 숫자 비교엔 약하고 모양 알아보기엔 강합니다. 선 30개 중 혼자 치솟는 선은 0.5초면 찾아요.
# 그래프 = 예쁜 그림이 아니라 '빠른 판독' 도구. 혼자 분석할 때도, 남에게 보여줄 때도.


# =============================================
# 2. plt 와 그래프 4단계 - 그리고 한글 폰트
# =============================================
# matplotlib = 파이썬 그래프 도구 전체. 큰 공구 창고.
# pyplot     = 그 창고 안에서 자주 쓰는 것만 모은 공구함.
# plt        = 그 공구함의 별명. numpy 는 np, pandas 는 pd 와 같은 약속입니다.
#   import matplotlib.pyplot as plt
#   자주 하는 실수 - 가운데 점 빠뜨림(matplotlib pyplot) / 철자(matplotlip) / as plt 빠뜨림
#
# 그래프 4단계 - 어떤 그래프든 같고, 2단계 명령 이름만 바뀝니다.
#   1 준비(import·데이터) -> 2 그리기(plot, 화면엔 아직 없음) -> 3 꾸미기(title·legend) -> 4 show
# 비유: 재료 손질 -> 조리 -> 접시에 담기 -> 손님에게 내놓기. show 가 '내놓기' 입니다.
print("=" * 60)
print("[2] 공구함 확인 -", plt.__name__)
print("    글꼴:", plt.rcParams["font.family"], plt.rcParams["axes.unicode_minus"])

plt.plot([1, 2, 3], [862, 865, 872])  # 2 그리기 - 아직 창이 안 뜹니다
plt.show()  # 4 보여주기 - 여기서 뜹니다

# show 는 마침표. 맨 마지막에 한 번만. 중간에 쓰면 뒤에 붙인 제목은 빠지고 창이 쪼개져 뜹니다.
# 한글이 네모(□□)로 깨지는 이유 - 코드 오류가 아니라 글꼴 문제. 기본 글꼴엔 한글이 없습니다.
# rcParams = matplotlib 전체 기본 설정 모음. 한 번 바꾸면 뒤의 모든 그래프에 적용 -> 맨 위에 둡니다.
#   plt.rcParams['font.family'] = 'Malgun Gothic'   # 윈도우·코랩. 맥은 'AppleGothic'
#   plt.rcParams['axes.unicode_minus'] = False       # 한글 글꼴에서 -3 의 '-' 깨짐 방지


# =============================================
# 3. plt.plot - 짝지어 잇는 것뿐입니다
# =============================================
# plt.plot(x, y) 가 하는 일은 두 가지뿐 - 1) x 와 y 를 같은 순서끼리 짝지어 점을 만들고
#                                          2) 그 점을 순서대로 선으로 잇는다
# 비유: 번호대로 점 잇기 놀이. 그래서 선 그래프는 시간처럼 '이어지는 변화'에 씁니다.
# A호기·B호기처럼 순서 없는 항목 비교는 선이 아니라 막대입니다 (8번).
print("=" * 60)
print("[3] plot 은 짝지어 잇습니다")
print("    짝:", list(zip([1, 2, 3], [10, 20, 15])))

plt.plot([855, 857, 860, 862, 865])  # [3-1] y 만 넣으면 x 는 0,1,2,3,4 자동
plt.show()
# 파이썬은 0 부터 셉니다. 측정 순서만 빨리 볼 땐 y 만, 가로축에 뜻이 있으면 x 를 직접.

print()
print("[3-2] x 와 y 의 개수가 다르면")
try:
    plt.plot([1, 2, 3, 4, 5], [855, 857, 860])
except ValueError as e:
    print("   ", type(e).__name__, "-", e)
plt.close()  # 망가진 그림은 치웁니다

print()
print("[3-3] 데이터 출처 두 가지 - 리스트도, 표의 열도 그대로 plot 에")
print("    로트A 온도 열:", lot_a["온도"].head(3).tolist(), "...", len(lot_a), "개")
plt.plot(lot_a["측정시각"], lot_a["온도"])  # 위의 리스트 대신 표의 열 두 개
plt.show()

# 그리기 = '데이터 준비 + plot 한 줄'. 준비가 절반입니다. 그리기 전에 볼 것 셋
#   숫자인가(dtypes) / 빈 칸(isna·dropna) / 순서(sort_values - 섞이면 선이 엉킴)
# 그래프가 이상할 때 점검표 (증상 -> 원인)
#   안 보임 -> show 누락 / ValueError -> x·y 개수 다름
#   한글 네모 -> 글꼴 설정 누락 / 여러 장으로 쪼개짐 -> show 를 중간에 씀


# =============================================
# 4. 선 꾸미기 - 색 · 선 모양 · 마커
# =============================================
# 옵션 = 이름을 붙여 넘기는 값. 안 쓰면 기본값. 쉼표로 계속 이어 붙입니다.
#   color      선 색     'red' 'blue' 'green' 'orange' 'black' 'gray'  (따옴표 필수)
#   linestyle  선 모양   '-' 실선(기본) · '--' 점선 (흑백 인쇄에서도 구분됨)
#   marker     점 표시   'o' 동그라미 · 's' 네모
# 색은 뜻 있게 - 빨강은 위험, 파랑은 안정. 색이 많으면 오히려 정신없습니다.
# 마커를 다는 이유 - 선은 측정값 사이를 곧게 이은 것일 뿐입니다.
# 비유: 생일마다 벽에 연필로 찍은 키 표시. 점 사이 날짜엔 잰 적이 없습니다. 마커 = 실제로 잰 자리.
print("=" * 60)
print("[4] 같은 데이터, 옷차림만 바꿉니다")
plt.plot(lot_a["측정시각"], lot_a["온도"], color="red", linestyle="--", marker="o")
plt.show()
print("    마커 개수 = 실제로 잰 횟수:", len(lot_a))

# 16진수 색 코드 = '#RRGGBB'. 앞 두 자리 빨강, 가운데 초록, 뒤 파랑의 세기 (00 약함 ~ FF 셈).
#   외우지 말고 color picker 에서 골라 복사. 'red' 는 쉽지만 몇 개뿐, '#FF5733' 은 아무 색이나.
#   보고서 그래프 색을 같은 코드로 통일하면 전문적으로 보입니다.
plt.plot(lot_a["측정시각"], lot_a["온도"], color="#FF5733", marker="o")
plt.plot(lot_b["측정시각"], lot_b["온도"], color="#2E86AB", marker="s")
plt.show()


# =============================================
# 5. 여러 선 겹치기 - label 과 legend 는 짝
# =============================================
# plot 을 여러 번 쓰면 show 전까지 그린 선이 한 그래프에 겹칩니다(색은 자동). 혼자 튀는 선이 바로 보여요.
# label  = 선에 이름을 적어 두는 것     plt.plot(..., label='로트A')
# legend = 적어 둔 이름을 보여주는 상자   plt.legend()
# 비유: label 은 그림 뒷면에 이름 적기, legend 는 게시판에 "파란 선 = 로트A" 쪽지 붙이기.
# ★ legend 를 빠뜨리면 오류 없이 범례만 안 나옵니다. 가장 흔한 실수.
print("=" * 60)
print("[5] 두 배치를 겹쳐 그립니다")
plt.plot(lot_a["측정시각"], lot_a["온도"], label="로트A")
plt.plot(lot_b["측정시각"], lot_b["온도"], label="로트B")
plt.legend(loc="lower left")  # 범례 위치
plt.show()

# loc = location. 데이터가 빈 쪽으로 - 'upper left' 'upper right' 'lower left' 'lower right'
#   안 쓰면 'best' (덜 가리는 자리를 알아서). 마음에 안 들 때만 직접 옮깁니다.
# 주의) 단위가 비슷한 것끼리 겹칩니다. 온도(850대)와 CP값(0.4대)을 같이 그리면
#       CP값 선이 바닥에 깔려 안 보입니다 (실습 1 의 ③).

print()
print("[5-1] 로트A 선이 푹 꺼진 두 자리 - 그림에서 찾고 표로 확인")
dip = lot_a[lot_a["온도"] < 856]
print(dip[["측정시각", "온도", "OP값", "상태"]].to_string(index=False))

print()
print("[5-2] 함정 - x 축이 글자면 '먼저 나온 순서'로 칸이 생깁니다")
plt.close("all")
plt.plot(lot_c["측정시각"], lot_c["온도"], label="로트C")  # 로트C 는 09:00 이 없음
plt.plot(lot_a["측정시각"], lot_a["온도"], label="로트A")
ticks = [t.get_text() for t in plt.gca().get_xticklabels()]  # 가로축 글자를 읽어 옴
print("    가로축 첫 칸:", ticks[0], "/ 마지막 칸:", ticks[-1])
plt.legend()
plt.show()

# 글자 축은 크기순이 아니라 '먼저 나온 순'. 로트C 를 먼저 그려서 09:00 이 맨 뒤로 밀렸습니다.
# 오류도 경고도 없습니다. 고치는 법 - 시각이 다 있는 배치(로트A)를 먼저 그립니다.


# =============================================
# 6. 틀과 눈금 - figsize · grid · xticks
# =============================================
# figure = 도화지 한 장. plt.figure(figsize=(가로, 세로)) 로 크기를 인치로 정합니다.
# ★ figure 는 plot 보다 먼저 (도화지를 펴고 나서 그립니다). 뒤에 쓰면 빈 도화지가 한 장 더 생깁니다.
print("=" * 60)
print("[6] figure 를 plot 뒤에 쓰면")
plt.close("all")
plt.plot([1, 2, 3], [855, 860, 862])  # 먼저 그려 버리고
plt.figure(figsize=(10, 4))  # 그다음 도화지를 폄
print("    열린 도화지:", plt.get_fignums(), "/ 지금 칸의 선:", len(plt.gca().get_lines()))
plt.close("all")
# get_fignums = 열린 도화지 번호, gca = 지금 칸. 선은 1번에, 크기는 빈 2번에 - "크기가 안 먹혀요"의 정체.

print()
print("[6-1] 바른 순서 - 도화지 먼저, 그리고 격자")
plt.figure(figsize=(10, 4))  # 시간 흐름 데이터는 가로를 길게
plt.plot(lot_a["측정시각"], lot_a["온도"], marker="o")
plt.grid(True, alpha=0.3)  # 흐린 격자
plt.show()

# grid = 값 읽기를 돕는 보조선(주인공 아님). alpha = 진하기 0~1. 진하면 데이터보다 튀니 0.3 쯤.
print()
print("[6-2] 눈금 글자 바꾸기 - 데이터는 그대로, 보여주는 글자만")
pos = [1, 2, 3, 4, 5]
labels = ["월", "화", "수", "목", "금"]
plt.plot(pos, [855, 857, 860, 862, 865])
plt.xticks(pos, labels)  # 1 자리에 '월', 2 자리에 '화' ...
plt.show()
print("    위치", len(pos), "개 / 글자", len(labels), "개 <- 다르면 ValueError")
# 글자가 길어서 겹치면 기울입니다 -> plt.xticks(rotation=45)  (9번에서 씁니다)


# =============================================
# 7. 제목 · 축 이름 · 파일로 저장 - 이게 있어야 '완성'
# =============================================
# 제목·축·범례가 없는 그래프는 미완성입니다. 며칠 뒤엔 그린 사람도 모릅니다.
#   plt.title('제목') 위쪽 가운데 / plt.xlabel('이름') 가로축 / plt.ylabel('이름') 세로축
# 나쁜 제목 '온도'  ->  좋은 제목 '로트C 측정시각별 온도 변화' (무엇을 + 어떤 기준으로)
# 축 이름엔 단위까지. 70 이 70도인지 70% 인지 모릅니다 -> '온도(℃)', 'OP값(%)'
# savefig = 그림을 파일로 남기기. plt.savefig('파일.png', dpi=150)  (dpi 높이면 선명)
# ★ savefig 는 show 보다 먼저. 창을 닫으면 그림이 치워져서, 그 뒤 저장하면 백지가 저장됩니다.
print("=" * 60)
print("[7] 다섯 동작 - 펴고 > 그리고 > 달고 > 찍고 > 보여준다")
fname = "로트C_온도.png"
plt.figure(figsize=(10, 4))  # 펴고
plt.plot(lot_c["측정시각"], lot_c["온도"], marker="o")  # 그리고
plt.title("로트C 측정시각별 온도 변화")  # 달고
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.grid(True, alpha=0.3)
plt.savefig(os.path.join(OUT, fname), dpi=150)  # 찍고 (show 바로 앞)
plt.show()  # 보여준다
print("    저장:", OUT_SHOW + "/" + fname, os.path.exists(os.path.join(OUT, fname)))

print()
print("[7-1] 창을 닫은 뒤 저장하면")
plt.close("all")  # 창을 닫은 것과 같은 상태
plt.savefig(os.path.join(OUT, "빈그림_나쁜예.png"))
small = os.path.getsize(os.path.join(OUT, "빈그림_나쁜예.png"))
print("    빈 그림이 더 작은가:", small < os.path.getsize(os.path.join(OUT, fname)), "<- 백지")

# 자리가 정해진 건 셋뿐 - figure 맨 앞 / savefig show 바로 앞 / show 맨 뒤
# 그 사이 title · xlabel · ylabel · legend · grid 끼리는 순서를 바꿔도 결과가 같습니다.
# 읽을 수 있는 그래프 체크리스트 - 제목 / 축 이름(단위) / 범례(선이 여럿이면) / 크기
# 화려함보다 이 넷을 안 빠뜨리는 게 먼저. 엉성한 그래프는 분석 전체를 의심받게 합니다.


# =============================================
# 실습 1 - 선 그래프 완성하기 (교재 17-1 실습 2~6)
# =============================================
# [문제]
# ① 로트A 와 로트C 를 색·마커를 달리해 가로로 긴 틀에 겹쳐 그리고 제목·축·범례를 다세요.
# ② (배치, 색) 목록을 반복문으로 돌려 세 배치를 한 그래프에 그리고 png 로 저장하세요.
# ③ 로트C 의 온도·OP값·CP값 범위를 재고, 셋을 한 그래프에 올릴 수 있게 보정하세요.
#    (그냥 겹치면 CP값 선이 바닥에 깔립니다.) 보정한 사실은 범례에 적습니다.
print("=" * 60)
print("[실습 1] 선 그래프 완성")

# ①
plt.figure(figsize=(10, 4))
plt.plot(lot_a["측정시각"], lot_a["온도"], label="로트A", color="blue", marker="o")
plt.plot(lot_c["측정시각"], lot_c["온도"], label="로트C", color="red", marker="s")
plt.title("로트A vs 로트C 온도 변화")
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.legend(loc="upper left")
plt.show()

# ②
lots = [("로트A", "blue"), ("로트B", "green"), ("로트C", "red")]
plt.close("all")
plt.figure(figsize=(10, 4))  # 도화지는 반복문 밖에 한 번
for name, color in lots:
    sub = df[df["배치"] == name]
    plt.plot(sub["측정시각"], sub["온도"], label=name, color=color, marker="o")
plt.title("배치별 온도 비교")  # 꾸미기도 반복문 밖
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.legend()
print("    ② 반복", len(lots), "번 / 그려진 선", len(plt.gca().get_lines()), "개")
plt.savefig(os.path.join(OUT, "배치별_온도.png"))
plt.show()

# ③ 세 열의 범위부터 잽니다. 교재는 진동 * 20, 여기선 온도 - 800 · CP값 * 100
for col in ("온도", "OP값", "CP값"):
    print("    ③", col, lot_c[col].min(), "~", lot_c[col].max())
plt.figure(figsize=(10, 4))
plt.plot(lot_c["측정시각"], lot_c["온도"] - 800, label="온도-800", marker="o")
plt.plot(lot_c["측정시각"], lot_c["OP값"], label="OP값(%)", marker="s")
plt.plot(lot_c["측정시각"], lot_c["CP값"] * 100, label="CP값×100", marker="^")
plt.title("로트C 센서 종합 - 보정 후")
plt.xlabel("측정시각")
plt.ylabel("보정값 (원래 단위 아님)")
plt.legend()
plt.show()
row930 = lot_c[lot_c["측정시각"] == "09:30"]
print("    ③ 09:30 온도", row930["온도"].item(), "/ OP값", row930["OP값"].item())
print("       로트C 온도-OP값 상관:", round(lot_c["온도"].corr(lot_c["OP값"]), 3))

# 축 하나에 그냥 올리면 가장 큰 값(온도)에 맞춰져 CP값이 바닥에 눌립니다. 그래서 보정합니다.
# 09:30 에서 온도는 솟고(865.6) OP값은 바닥(7.7) - 두 선이 X 자로 엇갈립니다.
# 보정했으면 꼭 적습니다. 안 적으면 보는 사람은 온도가 60도인 줄 압니다.


# =============================================
# 8. 선이냐 막대냐 - 네 그래프 고르는 기준
# =============================================
# 여기부터 17-2. 그리기 명령이 셋 늘어납니다 - bar · hist · scatter
# 비유: 한 아이의 키를 해마다 재면 선(학년 사이에도 키는 있었음). 1반·2반 평균 키는 막대(1.5반은 없음).
print("=" * 60)
print("[8] 가로축 두 칸 '사이'에 값이 있나 -> 있으면 선, 없으면 막대")
for want, kind, cmd in (
    ("시간 변화", "선 그래프  ", "plt.plot   "),
    ("항목 비교", "막대 그래프", "plt.bar    "),
    ("값의 분포", "히스토그램 ", "plt.hist   "),
    ("두 값 관계", "산점도     ", "plt.scatter"),
):
    print("    ", want, "|", kind, "|", cmd)

# 기준은 데이터 생김새가 아니라 '내가 무엇을 알고 싶은가'. 질문을 먼저 적고 그래프를 고릅니다.


# =============================================
# 9. 막대 그래프 - bar · barh · 그리고 축 자르기라는 속임수
# =============================================
# plt.bar(항목, 값) - 첫 자리는 항목 이름, 둘째 자리는 막대 높이. 개수는 같아야 합니다.
#   color  막대 색. 리스트로 주면 막대마다 다른 색 (목록 순서 = 막대 순서)
#   width  막대 굵기. 기본 0.8. 0.5 처럼 줄이면 가늘고 틈이 넓어집니다
print("=" * 60)
print("[9] 막대로 그릴 값 - 배치별 평균 온도")
temp_mean = df.groupby("배치")["온도"].mean()  # 교재 14단원 groupby
print(temp_mean.round(2).to_string())

plt.bar(temp_mean.index, temp_mean.values)  # index = 항목, values = 값
plt.title("배치별 평균 온도")
plt.ylabel("온도(℃)")
plt.show()

# 막대 위에 값 적기 - plt.text(가로 위치, 세로 위치, 글자). 보고용일 때.
plt.bar(temp_mean.index, temp_mean.values, color=["blue", "blue", "red"], width=0.5)
for name, value in temp_mean.items():  # (이름, 값) 한 쌍씩
    plt.text(name, value, round(value, 1), ha="center", va="bottom")
plt.title("배치별 평균 온도 - 로트C 강조")  # 문제 항목만 빨강
plt.show()

# barh = 가로 막대(h = horizontal). 이름이 길거나 많을 때, 순위표. 단위는 xlabel 쪽으로.
plt.barh(temp_mean.index, temp_mean.values)
plt.xlabel("온도(℃)")
plt.show()

print()
print("[9-1] 축 자르기 - 그림이 거짓말하는 가장 흔한 방법")
print("    최대 / 최소 =", round(temp_mean.max() / temp_mean.min(), 4))
print("    858 을 바닥으로 잡으면:", [round(float(v) - 858, 2) for v in temp_mean.values])
plt.bar(temp_mean.index, temp_mean.values)
plt.ylim(858, 861)  # 세로축을 858~861 만 보이게
plt.title("축을 자른 그림 - 차이가 부풀려 보입니다")
plt.show()

# 실제 차이는 0.23% 인데, 바닥을 858 로 자르면 로트C 가 로트A 의 약 6배로 보입니다.
# 비유: 키 148·150·151cm 를 147cm 위만 나오게 찍으면 한 명이 네 배로 보입니다.
# 개수·금액은 반드시 0 부터. 온도처럼 0 이 바닥이 아닌 값은 자르되 "어디부터"를 밝힙니다.

print("[9-2] 항목은 값 큰 순으로:", temp_mean.sort_values(ascending=False).round(2).to_dict())

print()
print("[9-3] 긴 이름은 rotation 으로 기울입니다")
plt.figure(figsize=(9, 3.5))
plt.bar(lot_a["측정시각"], lot_a["OP값"])
plt.xticks(rotation=45)  # 시각 15개가 겹치지 않게
plt.ylabel("OP값(%)")
plt.tight_layout()  # 기울인 글자가 잘리지 않게 (12번에서 다시)
plt.show()
try:
    plt.bar(["로트A", "로트B", "로트C"], [858.4, 859.8])  # 항목 3, 값 2
except ValueError as e:
    print("    항목과 값의 개수가 다르면:", type(e).__name__)
plt.close("all")

# 막대 규칙 넷 - 세로축 0부터 / 값 크기 순 / 범주 비교는 막대 / 항목·값 개수 같게


# =============================================
# 실습 2 - 세어서 그리고, 평균 내서 그리기 (교재 17-2 실습 1·2)
# =============================================
# [문제]
# ① 상태 열을 value_counts 로 세어 막대로 그리세요.
# ② 배치별 평균 OP값을 groupby 로 구해 막대로 그리고, 평균 온도 순서와 비교하세요.
print("=" * 60)
print("[실습 2] 범주별 집계 막대")

state_count = df["상태"].value_counts()  # ①
print("    ① 상태별:", state_count.to_dict(), "/ 검산", state_count.sum(), "=", len(df))
plt.bar(state_count.index, state_count.values)
plt.title("상태별 개수")
plt.ylabel("줄 수")
plt.show()

op_mean = df.groupby("배치")["OP값"].mean()  # ②
print("    ② 평균 OP값:", op_mean.round(2).to_dict())
print("       평균 온도 :", temp_mean.round(2).to_dict())
plt.bar(op_mean.index, op_mean.values)
plt.title("배치별 평균 OP값")
plt.ylabel("OP값(%)")
plt.show()

# 평균 온도는 A < B < C, 평균 OP값은 A > B > C. 순서가 반대입니다.
# 다만 막대는 배치별로 뭉친 평균이라 '줄 하나하나도 그런가'는 모릅니다 -> 11번 산점도에서.


# =============================================
# 10. 히스토그램 - 한 열이 어디에 몰렸나
# =============================================
# 막대와 헷갈리면 넣는 목록 개수로 구별 -
#   plt.bar(항목, 값)  두 개, 내가 계산한 값 / plt.hist(숫자목록) 한 개, 구간 나눠 세기는 matplotlib 이
# 세로축은 언제나 '개수'. 비유: 마흔 명을 키 140~145 · 145~150 줄에 나눠 세우고 줄마다 세기.
# 분포 = 값들이 어느 구간에 얼마나 몰렸는지의 모양. 평균·최대·최소로는 안 보입니다.
print("=" * 60)
print("[10] 숫자 여섯 개로는 모양이 안 보입니다")
print(df["온도"].describe().round(2).to_string())

plt.hist(df["온도"])
plt.title("온도 분포")
plt.xlabel("온도(℃)")
plt.ylabel("개수")
plt.show()

print()
print("[10-1] hist 는 센 결과도 돌려줍니다 - 눈으로만 보지 말고 숫자로")
counts, edges, _ = plt.hist(df["온도"])  # 구간별 개수, 구간 경계, 그림 조각
plt.close()
print("    구간별 개수:", [int(c) for c in counts])
print("    구간 경계  :", [round(float(e), 2) for e in edges])
print("    개수 합계  :", int(counts.sum()), "<- 전체 줄 수와 같아야 합니다")
# _ (밑줄) = "세 번째는 안 쓴다" 표시. 경계 11개 사이에 칸 10개 (울타리와 칸).

# bins = 몇 칸으로 쪼갤지(기본 10). ★ 폭이 아니라 '개수'. bins=5 는 전체를 5칸으로.
# 비유: 마흔 명을 줄 2개에 세우면 뭉개지고, 줄 30개에 세우면 울퉁불퉁.
print()
print("[10-2] bins 를 바꿔 보기 - 데이터는 그대로, 배율만")
for b in (3, 5, 8, 20, 50):
    cb, _, _ = plt.hist(df["온도"], bins=b)
    plt.close()
    print(f"    bins={b:>2} -> 빈 칸 {int((cb == 0).sum()):>2} / 최고 {int(cb.max()):>2}")

plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)  # 한 화면에 둘 (12번에서 자세히)
plt.hist(df["온도"], bins=5)
plt.title("bins=5 - 굵게")
plt.subplot(1, 2, 2)
plt.hist(df["온도"], bins=20)
plt.title("bins=20 - 잘게")
plt.show()

# 정답은 없습니다. 출발점은 개수의 제곱근(44개면 6~7, 100개면 10). 여러 bins 에서 똑같이 보이는 것만 믿습니다.
# 분포 읽는 3단계 (그릴 줄 아는 것과 읽을 줄 아는 것은 다른 일)
#   1 중심 - 봉우리 위치 ≈ 평균 / 2 퍼짐 - 덩어리 폭 ≈ 표준편차 / 3 이상 - 외톨이 막대 = 점검 대상


# =============================================
# 실습 3 - 분포를 읽고 벗어난 줄 꺼내기 (교재 17-2 실습 3·4)
# =============================================
# [문제]
# ① 온도 분포를 bins=8 로 그리세요.
# ② 평균·표준편차를 구해 분포의 중심·퍼짐과 맞춰 보세요.
# ③ 평균 ± 표준편차 2배 밖으로 나간 줄을 조건 필터로 꺼내세요. (교재는 '78 이상'이었습니다)
print("=" * 60)
print("[실습 3] 분포 읽기")
counts8, _, _ = plt.hist(df["온도"], bins=8)  # ①
plt.title("온도 분포 (bins=8)")
plt.xlabel("온도(℃)")
plt.ylabel("개수")
plt.show()
print("    ① 구간별 개수:", [int(c) for c in counts8])

mean_t, std_t = df["온도"].mean(), df["온도"].std()  # ②
print("    ② 중심(평균):", round(mean_t, 1), "/ 퍼짐(표준편차):", round(std_t, 1))

high, low = mean_t + 2 * std_t, mean_t - 2 * std_t  # ③
outside = df[(df["온도"] >= high) | (df["온도"] <= low)]
print("    ③ 범위", round(low, 2), "~", round(high, 2), "/ 벗어난 줄", len(outside), "개")
print(outside[["측정시각", "배치", "온도", "OP값", "상태"]].to_string(index=False))

# 벗어난 세 줄의 사정이 다릅니다.
#   852.1 · 854.3 두 줄은 '승온'이고 OP값이 높습니다 - 다시 데우는 중이라 설명이 됩니다.
#   865.6 한 줄은 '정상' 인데 OP값이 7.7 - 이 줄을 먼저 봐야 합니다.
# 온도 하나만 봐서는 판단이 안 됩니다. 두 열을 같이 보는 그림이 다음 산점도입니다.


# =============================================
# 11. 산점도 - 두 값의 관계
# =============================================
# plot 은 값 하나의 변화, hist 는 값 하나의 분포, scatter 는 값 두 개의 관계.
# plt.scatter(가로 값, 세로 값) - 한 줄마다 점 하나. 점만 찍고 잇지 않습니다. 순서도 상관없습니다.
# 비유: 운동장에서 가로는 키, 세로는 달리기 기록 자리에 한 명씩 서기. 손은 안 잡습니다.
print("=" * 60)
print("[11] 산점도 - 온도와 OP값")
print("    점 개수:", len(df))
plt.scatter(df["온도"], df["OP값"])
plt.title("온도와 OP값의 관계")
plt.xlabel("온도(℃)")
plt.ylabel("OP값(%)")
plt.show()

# 점 옵션 셋
#   color  점 색       그룹 구분 (정상 파랑, 승온 빨강)
#   s      점 크기     size. 안 보이면 키우고, 뭉치면 줄이고
#   alpha  투명도      0.3~0.5 로 낮추면 많이 겹친 곳은 진하게 -> 밀도가 보입니다 (아래 11-2)
# 점들의 모양 셋 - 오른쪽 위로 줄지음(양) / 오른쪽 아래로(음) / 둥글게 흩어짐(관계 없음)
print()
print("[11-1] 모양을 숫자 하나로 - 교재 14단원의 corr")
print("    온도 - OP값:", round(df["온도"].corr(df["OP값"]), 3), "<- 음의 관계")
print("    온도 - CP값:", round(df["온도"].corr(df["CP값"]), 3), "<- 관계 없음")
print("    공정 회차 - 세정기:", round(proc["측정시각"].corr(proc["세정기"]), 3), "<- 양의 관계")
# 공정 로그의 측정시각은 글자가 아니라 1~120 회차 번호(숫자)입니다. 이름만 같아요.

print()
print("[11-2] 기준선 - plt.axhline(y=값)")
print("    OP값 90 이상인 줄:", len(df[df["OP값"] >= 90]), "개 <- 선 위에 놓일 점")
plt.scatter(df["온도"], df["OP값"], s=60, alpha=0.4)  # 점 크게, 반투명
plt.axhline(y=90, color="red", linestyle="--")  # 가로 기준선
plt.axvline(x=860, color="gray", linestyle=":")  # 세로 기준선
plt.show()

try:
    plt.scatter(df["온도"], df["OP값"][:10])  # 두 목록 길이가 다르면
except ValueError as e:
    print("    길이가 다르면:", type(e).__name__, "-", e)
plt.close("all")

# axhline = ax(축) + h(가로) + line(선). 세로는 axvline (v = vertical)
# 기준값(90)은 사람이 정한 숫자. 실무에서는 현장 기준·규격서에서 가져옵니다.
# 주의) 상관은 인과가 아닙니다. 아이스크림 판매와 물놀이 사고는 같이 늘지만 둘 다 여름 때문.


# =============================================
# 실습 4 - 색과 기준선을 얹은 산점도 (교재 17-2 실습 5·6)
# =============================================
# [문제]
# ① 상태를 색 이름으로 바꿔(정상=파랑, 승온=빨강) 점 색으로 쓰고 OP값 90 기준선을 그으세요.
# ② 빨간 점 두 개의 좌표를 표로 꺼내세요.
# ③ 스스로 고른 두 열(온도와 CP값)로 산점도를 그리고 관계 방향을 해석하세요.
print("=" * 60)
print("[실습 4] 상태별 색 산점도")

color_map = df["상태"].map({"정상": "blue", "승온": "red"})  # ①
print("    ① 색:", color_map.value_counts().to_dict(), "/ 상태:", state_count.to_dict())
plt.scatter(df["온도"], df["OP값"], color=color_map, alpha=0.6)
plt.axhline(y=90, color="red", linestyle="--")
plt.title("온도와 OP값 - 상태별 색과 기준선")
plt.xlabel("온도(℃)")
plt.ylabel("OP값(%)")
plt.show()

print("    ② 빨간 점:")  # ②
print(df[df["상태"] == "승온"][["측정시각", "온도", "OP값"]].to_string(index=False))

plt.scatter(df["온도"], df["CP값"], alpha=0.6)  # ③
plt.title("온도와 CP값의 관계")
plt.xlabel("온도(℃)")
plt.ylabel("CP값")
plt.show()
cp = df["CP값"]
print("    ③ 상관", round(df["온도"].corr(cp), 3), "/ 중앙값", cp.median(), "최대", cp.max())

# map = 값을 딕셔너리에서 찾아 바꿔 주는 함수. 없는 값은 NaN 이 되어 터지니 value_counts 로 먼저 셉니다.
# 빨간 두 점 + 오른쪽 아래 외톨이(865.6, 7.7) = 실습 3 에서 꺼낸 그 세 줄. 그래프를 바꿔도 같으면 믿을 만합니다.
# 온도-CP값은 줄을 안 짓고 중앙값 근처에 납작하게 깔립니다. '관계 없음'도 결과입니다.


# =============================================
# 12. 한 화면에 여러 칸 - subplot, 그리고 전처리 검증
# =============================================
# plt.subplot(행, 열, 칸번호) - 화면을 바둑판으로 나누고 몇 번 칸에 그릴지 고릅니다.
#   칸 번호는 책 읽는 순서, 1 부터 (2행 2열이면 윗줄 1 2, 아랫줄 3 4)
#   title 각 칸 제목(subplot 다음에) / suptitle 전체 제목 / tight_layout 겹침 정리(show 직전)
# 비유: 도화지를 접어 칸을 만들고 "이번엔 왼쪽 칸" 하며 손을 옮겨 그리기.
print("=" * 60)
print("[12] 1행 2열 - 막대와 히스토그램 나란히")
plt.figure(figsize=(10, 4))  # 칸이 늘면 도화지도 키웁니다
plt.subplot(1, 2, 1)
plt.bar(temp_mean.index, temp_mean.values)
plt.title("배치별 평균 온도")
plt.subplot(1, 2, 2)
plt.hist(df["온도"], bins=8)
plt.title("온도 분포")
plt.suptitle("열처리 온도 요약")
plt.tight_layout()
plt.show()  # show 는 맨 끝에 한 번

try:
    plt.subplot(2, 2, 0)  # 0 부터 세면
except ValueError as e:
    print("    칸 번호 0:", type(e).__name__, "-", e)
plt.close("all")

# 시각화는 분석 전 과정의 '눈'. 불러오기 -> 구조 확인 -> 전처리 -> 시각화 검증 -> 리포트
# 전처리는 한 번에 안 끝납니다. 처리 전후를 그래프로 보고 다시 조정합니다.
print()
print("[12-1] 전처리 검증 - 빈 칸을 평균으로 채우면 분포가 어떻게 되나")
before = proc["OP값"].dropna()  # 교재 15단원 - 빈 칸 버리기
after = proc["OP값"].fillna(proc["OP값"].mean())  # 교재 15단원 - 평균으로 채우기
print("    개수    :", len(before), "->", len(after))
print("    평균    :", round(before.mean(), 2), "->", round(after.mean(), 2))
print("    표준편차:", round(before.std(), 2), "->", round(after.std(), 2))
plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
cb, _, _ = plt.hist(before, bins=10)
plt.title("빈 칸을 버리고")
plt.subplot(1, 2, 2)
ca, _, _ = plt.hist(after, bins=10)
plt.title("평균으로 채우고")
plt.suptitle("같은 열, 처리만 다름")
plt.tight_layout()
plt.show()
print("    버린 쪽:", [int(c) for c in cb])
print("    채운 쪽:", [int(c) for c in ca])

# 평균은 그대로인데 표준편차가 줄었습니다. 채운 값이 전부 평균 자리 한 칸에 몰렸기 때문.
# "빈 칸 0개" 숫자만으론 이 흔적이 안 보입니다. 나란히 그려야 보입니다.


# =============================================
# 실습 5 - 시각화 리포트 완성과 저장 (교재 17-2 실습 7·8)
# =============================================
# 리포트도 이야기 순서가 있습니다 - 큰 그림에서 세부로.
#   1 전체 현황 (막대) -> 2 분포 (히스토그램) -> 3 관계 (산점도) -> 4 결론 (한두 문장)
# [문제]
# ① 공정 로그의 크기와 빈 칸을 확인하고, 평균으로 채운 뒤 0 이 됐는지 검증하세요.
# ② 2×2 네 칸에 분포·범주·관계·판정을 그리고 칸마다 제목을 다세요.
# ③ tight_layout 으로 정리하고 png 로 저장한 뒤, 숫자로 결론을 쓰세요.
print("=" * 60)
print("[실습 5] 공정 데이터 리포트")
proc2 = proc.fillna(proc.mean(numeric_only=True))  # 숫자 열만 평균으로
n0, n1 = int(proc.isna().sum().sum()), int(proc2.isna().sum().sum())
print("    ① 크기", proc.shape, "/ 빈 칸", n0, "->", n1)
# isna().sum().sum() - 첫 sum 은 열마다 세기, 두 번째 sum 은 그걸 다 더하기

plt.figure(figsize=(12, 8))  # ②
plt.subplot(2, 2, 1)
plt.hist(proc2["소입로온도1존"], bins=11)  # 120개의 제곱근 ≈ 11
plt.title("소입로온도1존 분포")
plt.xlabel("온도(℃)")
plt.subplot(2, 2, 2)
line_count = proc2["라인"].value_counts()
plt.bar(line_count.index, line_count.values)
plt.title("라인별 개수")
plt.subplot(2, 2, 3)
plt.scatter(proc2["소입로온도1존"], proc2["OP값"], alpha=0.5)
plt.title("온도와 OP값의 관계")
plt.xlabel("온도(℃)")
plt.ylabel("OP값(%)")
plt.subplot(2, 2, 4)
result_count = proc2["result"].value_counts()
plt.bar(result_count.index, result_count.values, color=["blue", "red"])
plt.title("판정 결과")
plt.suptitle("열처리 공정 시각화 리포트")
plt.tight_layout()  # ③
plt.savefig(os.path.join(OUT, "시각화리포트.png"))  # show 보다 먼저
plt.show()
print("    ③ 저장:", os.path.exists(os.path.join(OUT, "시각화리포트.png")))

print()
print("[실습 5-1] 네 칸을 숫자로 확인")
c11, e11, _ = plt.hist(proc2["소입로온도1존"], bins=11)
plt.close()
print("    1번 칸:", [int(c) for c in c11])
print("    마지막 구간:", round(e11[-2], 1), "~", round(e11[-1], 1))
print("    라인별:", line_count.to_dict(), "/ 판정별:", result_count.to_dict())
print("    온도-OP값 상관:", round(proc2["소입로온도1존"].corr(proc2["OP값"]), 3))
bad = proc2[proc2["result"] == "이상"]
print("    이상", len(bad), "건 - 라인별", bad["라인"].value_counts().to_dict())
t1 = bad["소입로온도1존"]
print("    저온(<856)", (t1 < 856).sum(), "건 / 고온(>865)", (t1 > 865).sum(), "건")

# 결론 (숫자가 들어가고, 그림에서 확인되고, 다음 할 일이 따라오게)
#   1) 소입로온도1존은 120줄 중 60줄이 한 구간에 몰렸고, 869~870.8도에 외톨이 막대(2줄)가 있습니다.
#   2) 온도와 OP값은 음의 관계입니다 (-0.764). 온도가 낮은 줄일수록 OP값이 높습니다.
#   3) 이상 11건은 전부 양 끝 - 저온 9건, 고온 2건. 가운데 온도에는 이상이 없습니다.
#   4) 라인은 60 대 60 으로 같은데 이상은 야간 8 · 주간 3. 야간 저온 구간부터 봅니다.


# =============================================
# 마무리 - 오늘 세운 것
# =============================================
# 오늘 외울 다섯 동작 - "펴고 > 그리고 > 달고 > 찍고 > 보여준다"
#   figure(figsize) -> plot/bar/hist/scatter -> title·xlabel·ylabel·legend -> savefig -> show
#   plot(변화) · bar/barh(비교) · hist(분포, bins) · scatter(관계, s·alpha·axhline)
#   꾸미기 title · xlabel · ylabel(단위) · legend(loc) · xticks(rotation) · grid(alpha)
#   틀    subplot(행, 열, 칸번호 1부터) · suptitle · tight_layout
#
# 오늘 밟은 함정 - 전부 오류가 안 나는 것들입니다
#   ① label 만 쓰고 legend 를 빼면 범례가 조용히 안 나온다          (5번)
#   ② 글자 축은 먼저 나온 순서로 칸이 생긴다 (09:00 이 맨 뒤로)      (5-2)
#   ③ figure 를 plot 뒤에 쓰면 빈 도화지가 한 장 더 생긴다           (6번)
#   ④ show 뒤에 savefig 하면 백지가 저장된다                         (7-1)
#   ⑤ 막대 축을 자르면 0.23% 차이가 6배로 보인다                      (9-1)
#   ⑥ 평균으로 채우면 평균은 그대로인데 분포에 흔적이 남는다           (12-1)
#
# 01 단원부터의 습관이 오늘도 그대로 - "그림에서 본 것을 숫자로 한 번 더 센다"
#   히스토그램 외톨이 -> 조건 필터로 3줄 / 기준선 위 점 -> len 으로 / 이상 11건 -> 9 + 2
#   그림은 어디를 볼지 알려 주고, 숫자는 그게 맞는지 확인해 줍니다.
print("=" * 60)
print("04 단원 끝")
