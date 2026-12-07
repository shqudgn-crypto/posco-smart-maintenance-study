# =============================================
# 데이터분석 퀘스트 (브라우저 퀴즈 게임) 만들기
# =============================================
# 실행: VS Code 에서 이 파일을 열고 오른쪽 위 ▶ 버튼 -> 브라우저에서 게임이 열림.
# 문제/*.json 을 읽어 게임/template.html 에 넣고 퀴즈게임.html 로 저장한다.
# 문제 json 을 고쳤으면 다시 ▶ 만 누르면 반영됨. 만들어진 퀴즈게임.html 은 더블클릭으로도 열림.

import json
import os
import webbrowser

from 퀴즈 import HERE, load_units

TEMPLATE = os.path.join(HERE, "게임", "template.html")
OUT = os.path.join(HERE, "퀴즈게임.html")
MARK = "/*__QUIZ_DATA__*/null"


def build():
    with open(TEMPLATE, encoding="utf-8") as f:
        html = f.read()
    assert html.count(MARK) == 1, "template.html 에 데이터 자리표시자가 정확히 한 곳 있어야 함"
    # "</" 를 그대로 두면 문제 글에 </script> 가 있을 때 html 이 깨지므로 <\/ 로 바꿔 넣음
    data = json.dumps(load_units(), ensure_ascii=False).replace("</", "<\\/")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html.replace(MARK, data))
    return OUT


if __name__ == "__main__":
    path = build()
    print("만들었어요:", path)
    if not os.environ.get("NO_BROWSER"):  # 검사용으로 NO_BROWSER=1 이면 브라우저를 안 띄움
        webbrowser.open(path)
