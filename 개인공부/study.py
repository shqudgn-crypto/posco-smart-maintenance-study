# 노병후 코딩 공부 20261127

# 파이썬 완전 정복          -joon
# ======================================
# 변수와 자료형
# ======================================
# 2-1 변수 : 값을 담는 이름표를 붙인 상자

name = "지우"  # name 가 변수!!!
age = 33  # age 가 변수!!!
print(name)
print(age)  # 출력시 변수를 적는다

# ======================================
# 2-2 자료형 - 값에도 종류가 있다
a = 10  # 정수 int
b = 3.14  # 실수 float
c = "안녕"  # 문자열 str
d = True  # 불 bool     Trie / False 참/거짓중 하나!!

# 각 값의 자료형이 궁금하면 type
print(type(a))  # <class 'int'>
print(type(b))  # <class 'float'>
print(type(c))  # <class 'str'>
print(type(d))  # <class 'bool'>

# ======================================
# 2-3 형변환 - 자료형을 서로 바꾸기
num_str = "100"
num_int = int(num_str)  # 문자열 변수(num_str)를 int 정수로 변경
print(num_int + 50)

# int 정수 -> str 문자열
age = 33
message = "제 나이는 " + str(age) + "살 입니다."
# 여기서 str문자열 로 바꾼 이유는 * 문자열 끼리는  + 로 붙일 수 있음
print(message)

# str 문자열 -> float 실수
pi = float("3.11")  # float 실수 변경
print(pi)
print(type(pi))  # type 확인 <class 'float'>

# float 실수 -> int 정수
x = int(2.54)
print(x)  # 2 나온 이유는 !소수점 아래는 버림(.54 버림)

# ===========================================================================
print("=" * 50)
print("연습문제")
height = 172.3
print(type(height))  # class float

a = int("20")
b = int("50")
print(a + b)  # 70

age = 33
print("나는 " + str(age) + "살 입니다")


# ======================================
# 연산자
# ======================================
# 3-1 산술 연산자 - 사칙연산과 그 친구들
print(4 + 2)
print(4 - 2)
print(4 * 2)
print(4 / 2)  # 나눗셈은 무조건 소수점으로 답을줌

print(7 // 3)  # 몫 2
print(7 % 3)  # 나머지 1
print(2**10)  # 거듭제곱 2x2x2x2x2x~ 10번 곱한 값

# ======================================
# 3-2 비교 연산자 - 두 값을 견주다
# 두 값을 비교하여 참(True) 또는 거짓(False) 로 알려 주는 연산자 !!! 항상 불(bool)값
# == 같다           5 == 5  True
# != 다르다         5 != 3  True
# < 작다            3 < 5   True
# > 크다            3 > 5   False
# <= 작거나 같다    5 <= 5  True
# >= 크거나 같다    3 >= 5  False

# ======================================
# 3-3 논리 연산자 - 여러 조건을 묶기
# and (그리고)  : 둘 다 참일 때만 참
# or (또는)     : 하나라도 참이면 참
# not (아니다)  : 참↔거짓을 뒤집어요
print(True and False)  # False
print(True or False)  # True
print(not True)  # False

score = 85
print(score >= 60 and score <= 100)  # and 는 두 조건 모두 참이어야함
# score가 60보다는 크고 and 100는 작다 / True

# ======================================
# 3-4 할당 연산자 - 값을 갱신하는 지름길
money = 1000  # money(변수)를 1000으로 지정
money += 500  # money = money + 500
print(money)  # 1500
money -= 200
print(money)  # 1300
money *= 2
print(money)  # 2600

# a += 3    /   a = a + 3   /   3을 더해 다시 담기
# a -= 3    /   a = a - 3   /   3을 빼서 다시 담기
# a *= 3    /   a = a * 3   /   3을 곱해 다시 담기
# a /= 3    /   a = a / 3   /   3으로 나눠 다시 담기

# ======================================
# 3-5 연산 우선순위 - 무엇을 먼저 계산할까
print(2 + 3 * 4)  # 14
print((2 + 3) * 4)  # 20

# ===========================================================================
print("=" * 50)
print("연습문제")
print(17 // 5, 17 % 5)

a = 15 % 2  # 1
print(a)

coin = 100
coin += 50
coin *= 2
print(coin)  # 300


# ======================================
# 문자열 자유자재로
# ======================================
# 4-1 문자열 만들기와 인덱싱
word = "Python"
# P y t h o n
# 0 1 2 3 4 5   ! 뒤에서 부터는 -1, -2 ~

print(word[0])  # p
print(word[3])  # h
print(word[-1])  # n

# ======================================
# 4-2 슬라이싱 문자열을 잘라 내기
# 변수[시작 : 끝] !! 끝 번호는 포함하지 않습니다
# 예) [0 : 4] 는 0,1,2,3 까지입니다
word = "Python"
print(word[0:3])  # pyt   / 0,1,2번 = Pyt (끝 3은 포함 안 함)
print(word[3:])  # hon   / 3번부터 끝까지 = hon (끝을 비우면 '끝까지')
print(word[:3])  # pyt   / 처음부터 3번 전까지 = Pyt (시작을 비우면 '처음부터')
print(word[::2])  # pto   / 처음부터 끝까지 2칸씩 건너뛰며 = Pto
print(word[::-2])  # nhy   / 뒤에서 부터 끝까지 2칸씩 건너뛰며 = nhy

# ======================================
# 4-3 문자열 메서드 - 글자를 다루는 도구들
# 메서드(method) 기능
# 사용하는 법 : 문자열.기능()

# 대소문자 변환과 공백 제거 : upper / lower / strip
text = " Hello Python "
print(text.upper())  # HELLO PYTHON  모두 대문자로 변경
print(text.lower())  # hello python  모두 소문자로 변경
print(text.strip())  # Hello Python   양 끝의 공백 제거

# 나누기와 바꾸기 : split / replace
sentence = "사과,바나나,포도"
fruits = sentence.split(",")
print(fruits)
# ['사과', '바나나', '포도'] 쉼표를 기준으로 문자열 잘라 리스트로 만듬

msg = "나는 자바를 좋아해"
print(msg.replace("자바", "파이썬"))
# replace("자바", "파이썬") 는 문자열 안의 "자바"를 모두 "파이썬"으로 변경

# 찾기 : find
word = "banana"
# b a n a n a
# 0 1 2 3 4 5
print(word.find("a"))  # 1
print(word.find("z"))  # -1
# .find("a") 는 'a'가 처음 등장하는 위치(번호)를 알려 줘요
#  찾는 글자가 없으면 -1
