print(10 * 5)
print("10 * 5")
print("피자")

# 변수 - 값을 담는 이름표 붙인 상자
name = "병후"
age = 33
print(name)
print(age)

# 자료형 - 값의 종류
# 정수(int)     소수점 없는 숫자
# 실수(float)   소수점 있는 숫자 3.1920
# 문자열(str)   글자.문장(따옴표로 감쌈"") "안녕", "설비1호기"
# 불(bool)      참/거짓 둘 중 하나 True/False

a = 10
b = 3.298
c = "설비1호기"
d = True

print(type(a))
print(type(b))
print(type(c))
print(type(d))

# 형변환 - 자료형을 서로 바꾸기
num_str = "100"
num_int = int(num_str)  # 문자열(str)을 정수(int)로 변경
print(num_int + 20)  # 정수로 변경 출력

# 정수(int) -> 문자열(str)
age = 30
print("나는" + str(age) + "입니다")  # 변환하고자하는 값

# 문자열(str) -> 실수(float)
pi = float("3.2222")
print(pi)
print(type(pi))

# 실수(float) -> 정수(int)
x = int(3.1222)
print(x)  # 정수 변환시 반내림 적용

print("=" * 50)
print("연습 문제")
height = 172.42
print(type(height))  # 실수로 나옴
print(int(height))

a = "20"
b = "50"
print(int(a) + int(b))

age = 33
print("저는 " + str(age) + "세 입니다")  # 정수를 문자열(str) 바꿈

# 정수int,실수float,문자열str,참거짓bool

# 연산자
# 산술 연산자 -
# +
# -
# * 곱하기
# / 나누기
print(7 / 2)  # 3.5 소수점으로 나옴

# // 몫
# % 나머지
# ** 거듭제곱
print(9 // 3)  # 값 3명분
print(9 % 4)  # 나눌시 남은 값 1
print(2**10)  # 2를 10번 곱한 값

for i in range(5):
    print(i)

for i in range(1, 10):
    print(f"{i} 번째 입니다")

fruits = ["사과", "바나나", "키위"]
for fruit in fruits:
    print("나는", fruit, "좋아 한다")


# for dan in range(2, 10):
#     print(f"---- {dan}단 ----")
#     for i in range(1, 10):
#         print(f"{dan} x  {i} = {dan * i}")
