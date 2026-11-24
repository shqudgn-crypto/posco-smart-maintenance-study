# print("이동1")

# 출력
# print("안녕하세요")

# # 2) 변수와 자료형
# name = "홍길동"  # 문자열 str
# age = 12  # 정수 int
# height = 172.5  # 실수 float
# is_studed


# def add(num1, num2, giho):

#     if giho == "+":
#         return


# add(1, 2, "+")


# 삼각형 만들기
# 첫번쨰 5개~4~3~2~1
# 두번째 1개~2~3~4~5

n = 5

# range(끝)
# range(시작,끝)
# range(시작,끝,간격)

# 역삼각형 만들기
for i in range(n, 0, -1):
    print("*" * i)

# 삼각형 만들기
for i in range(1, n + 1):
    print(" " * (n - i) + "*" * i)
