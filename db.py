"""
db.py — المكان الوحيد اللي الديفيلوبر يعدّل فيه للربط بقاعدة بيانات الموقع.

المطلوب من fetch_products_from_db(): ترجّع list من dict بالشكل ده:
  id (نص فريد) | name | karat | weight (جرام) | price (جنيه) | cat | desc (اختياري)
  stock (الكمية) | slug (لعمل رابط المنتج) | image (اختياري) | emoji (اختياري)
حالياً بتقرأ من products.json للديمو.
"""
import json
import os
import time
from pathlib import Path

_CACHE = {"at": 0.0, "data": []}
_TTL = 60  # ثانية — عشان ما نضغطش على الداتا بيز مع كل رسالة


def fetch_products_from_db():
    # ---------- ديمو: ملف JSON ----------
    with open(Path(__file__).with_name("products.json"), encoding="utf-8") as f:
        return json.load(f)

    # ---------- مثال MySQL / PostgreSQL (SQLAlchemy) ----------
    # from sqlalchemy import create_engine, text
    # engine = create_engine(os.environ["DATABASE_URL"])   # mysql+pymysql://user:pass@host/db
    # with engine.connect() as c:
    #     rows = c.execute(text(
    #         "SELECT id, name, karat, weight, price, category AS cat, description AS `desc`, "
    #         "stock, slug, image FROM products WHERE stock > 0 AND active = 1")).mappings().all()
    # return [{**dict(r), "id": str(r["id"])} for r in rows]

    # ---------- مثال MongoDB (pymongo) ----------
    # from pymongo import MongoClient
    # col = MongoClient(os.environ["MONGO_URL"])["shop"]["products"]
    # return [{"id": str(d["_id"]), "name": d["name"], "karat": d["karat"], "weight": d["weight"],
    #          "price": d["price"], "cat": d.get("category"), "desc": d.get("description"),
    #          "stock": d.get("stock", 0), "slug": d.get("slug"), "image": d.get("image")}
    #         for d in col.find({"stock": {"$gt": 0}, "active": True})]


def get_products():
    if _CACHE["data"] and time.time() - _CACHE["at"] < _TTL:
        return _CACHE["data"]
    data = fetch_products_from_db()
    _CACHE.update(at=time.time(), data=data)
    return data


def save_lead(lead: dict):
    """بيانات عميل جاهز للشراء (name, phone, product). حالياً بتتسجل في ملف.
    الديفيلوبر: احفظها في جدول، أو ابعتها واتساب/إيميل لفريق المبيعات."""
    with open("leads.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(lead, ensure_ascii=False) + "\n")
