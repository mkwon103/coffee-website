"""
Vercel은 api/ 폴더 안의 파일을 서버리스 함수로 인식합니다.
이 파일은 루트의 app.py에 있는 Flask 앱(app)을 그대로 가져와서 노출만 해줍니다.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402

# Vercel의 @vercel/python 런타임이 "app" 이라는 이름의 WSGI 앱을 찾습니다.
