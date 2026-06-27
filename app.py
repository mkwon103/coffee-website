"""
원두 쇼핑몰 - Flask 메인 애플리케이션
초보 개발자도 쉽게 읽을 수 있도록 한글 주석을 충분히 남겨두었습니다.
"""
import os
import uuid
import sqlite3
from functools import wraps
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, g, flash
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "coffee-bean-secret-key-change-me")

# ------------------------------------------------------------------
# 기본 경로 설정
# ------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "coffee.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
ALLOWED_EXT = {"png", "jpg", "jpeg", "gif", "webp"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# 관리자 계정 (실서비스에서는 반드시 환경변수로 변경하세요)
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD_HASH = generate_password_hash(
    os.environ.get("ADMIN_PASSWORD", "admin1234")
)

# 원두 등급(로스팅) 표시용 뱃지 색상 매핑 (템플릿에서 사용)
ROAST_BADGE = {
    "라이트": "badge-light",
    "미디엄": "badge-medium",
    "다크": "badge-dark",
}


# ------------------------------------------------------------------
# DB 연결 관련 함수
# ------------------------------------------------------------------
def get_db():
    """요청마다 하나의 DB 커넥션을 g에 저장해서 재사용"""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """
    DB와 업로드 폴더를 초기화합니다.
    주의: flask run으로 실행할 때 'no such table' 오류가 나는 걸 막기 위해
    이 함수는 app.py가 '모듈로 로드되는 시점'에 바로 실행됩니다 (아래 init_db() 호출 참고).
    """
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            origin TEXT,
            roast_level TEXT,
            price INTEGER NOT NULL,
            description TEXT,
            image_filename TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


# 모듈이 import 되는 순간 바로 테이블을 생성합니다.
init_db()


# ------------------------------------------------------------------
# 유틸 함수
# ------------------------------------------------------------------
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


def save_image(file_storage):
    """
    업로드된 이미지를 저장하고 저장된 파일명을 반환합니다.
    한글 파일명이 그대로 저장되면 werkzeug의 secure_filename()이
    한글을 모두 제거해버려 빈 파일명 -> 500 에러가 나는 경우가 있어서,
    원본 파일명과 상관없이 uuid 기반의 영문 파일명으로 새로 만들어 저장합니다.
    """
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename):
        return None
    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    new_filename = f"{uuid.uuid4().hex}.{ext}"
    file_storage.save(os.path.join(app.config["UPLOAD_FOLDER"], new_filename))
    return new_filename


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            flash("관리자 로그인이 필요합니다.")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped


@app.context_processor
def inject_globals():
    """모든 템플릿에서 공통으로 쓸 변수 주입"""
    return {"roast_badge": ROAST_BADGE}


# ------------------------------------------------------------------
# 사용자(공개) 페이지
# ------------------------------------------------------------------
@app.route("/")
def index():
    db = get_db()
    products = db.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    return render_template("index.html", products=products)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    db = get_db()
    product = db.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if product is None:
        flash("상품을 찾을 수 없습니다.")
        return redirect(url_for("index"))
    return render_template("product_detail.html", product=product)


# ------------------------------------------------------------------
# 로그인 / 로그아웃
# ------------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and check_password_hash(
            ADMIN_PASSWORD_HASH, password
        ):
            session["is_admin"] = True
            flash("로그인되었습니다. 어서 오세요 ☕")
            return redirect(url_for("admin_dashboard"))
        flash("아이디 또는 비밀번호가 올바르지 않습니다.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("is_admin", None)
    flash("로그아웃되었습니다.")
    return redirect(url_for("index"))


# ------------------------------------------------------------------
# 관리자 페이지
# ------------------------------------------------------------------
@app.route("/admin")
@login_required
def admin_dashboard():
    db = get_db()
    products = db.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    return render_template("admin.html", products=products)


@app.route("/admin/add", methods=["GET", "POST"])
@login_required
def add_product():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        origin = request.form.get("origin", "").strip()
        roast_level = request.form.get("roast_level", "미디엄").strip()
        price = request.form.get("price", "").strip()
        description = request.form.get("description", "").strip()

        if not name or not price:
            flash("상품명과 가격은 필수 입력입니다.")
            return redirect(url_for("add_product"))

        try:
            price_int = int(price)
        except ValueError:
            flash("가격은 숫자만 입력해주세요.")
            return redirect(url_for("add_product"))

        image_filename = save_image(request.files.get("image"))

        db = get_db()
        db.execute(
            """INSERT INTO products
               (name, origin, roast_level, price, description, image_filename)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (name, origin, roast_level, price_int, description, image_filename),
        )
        db.commit()
        flash(f"'{name}' 상품이 등록되었습니다.")
        return redirect(url_for("admin_dashboard"))

    return render_template("add_product.html")


@app.route("/admin/delete/<int:product_id>", methods=["POST"])
@login_required
def delete_product(product_id):
    db = get_db()
    product = db.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if product and product["image_filename"]:
        image_path = os.path.join(app.config["UPLOAD_FOLDER"], product["image_filename"])
        if os.path.exists(image_path):
            os.remove(image_path)
    db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    db.commit()
    flash("상품이 삭제되었습니다.")
    return redirect(url_for("admin_dashboard"))


# ------------------------------------------------------------------
# 로컬 실행
# ------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
