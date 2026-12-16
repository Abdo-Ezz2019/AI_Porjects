"""ديمو Streamlit لشات بوت مبيعات الذهب — تشغيل: streamlit run app.py"""
import hmac
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from chatbot_core import DEFAULT_BASE_URL, DEFAULT_MODEL, stream_chat  # noqa: E402
from db import get_products  # noqa: E402

st.set_page_config(page_title="مساعد مجوهرات الذهب", page_icon="💍", layout="centered")
st.markdown("""
<style>
.stApp{direction:rtl}
[data-testid="stChatMessageContent"],[data-testid="stChatInput"] textarea{direction:rtl;text-align:right}
h1,h2,h3,p,label{text-align:right}
</style>""", unsafe_allow_html=True)

GREETING = "أهلاً بحضرتك في محلنا ✨ أنا هنا أساعدك تختار القطعة المناسبة. بتدوّر على إيه النهارده، هدية ولا ادخار ولا قطعة لنفسك؟"


def secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default



# ---------------- بوابة كلمة سر (اختيارية) للديمو العام ----------------
_pw = os.getenv("APP_PASSWORD") or secret("APP_PASSWORD")
if _pw and not st.session_state.get("authed"):
    entered = st.text_input("🔑 كلمة المرور", type="password")
    if entered:
        if hmac.compare_digest(entered, str(_pw)):
            st.session_state.authed = True
            st.rerun()
        else:
            st.error("كلمة المرور غلط")
    st.stop()

# ---------------- الشريط الجانبي ----------------
with st.sidebar:
    st.header("⚙️ الإعدادات")
    _env_key = os.getenv("LLM_API_KEY") or secret("LLM_API_KEY")
    if _env_key:
        api_key = _env_key
        st.caption("🔒 المفتاح محفوظ على السيرفر")
    else:
        api_key = st.text_input("مفتاح OpenRouter", type="password", help="من openrouter.ai/keys")
    model = st.text_input("الموديل", value=os.getenv("LLM_MODEL") or DEFAULT_MODEL,
                          help="مثال: openai/gpt-4o-mini أو openai/gpt-4o")
    base_url = os.getenv("LLM_BASE_URL") or DEFAULT_BASE_URL
    st.caption(f"المزود: {base_url}")
    if st.button("🗑️ محادثة جديدة", width="stretch"):
        st.session_state.messages = [{"role": "assistant", "content": GREETING, "products": []}]
        st.rerun()
    with st.expander("📦 كتالوج المنتجات (من الداتا بيز)"):
        st.dataframe(
            [{"المنتج": p["name"], "العيار": p["karat"], "الوزن": p["weight"],
              "السعر": p["price"], "المخزون": p["stock"]} for p in get_products()],
            hide_index=True, width="stretch")

st.title("💍 مساعد مجوهرات الذهب")
st.caption("نسخة تجريبية — الأسعار للتوضيح فقط")

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": GREETING, "products": []}]
if "pending" not in st.session_state:
    st.session_state.pending = None


def render_cards(products):
    if not products:
        return
    cols = st.columns(len(products))
    for col, p in zip(cols, products):
        with col.container(border=True):
            if p.get("image"):
                st.image(p["image"], width="stretch")
            else:
                st.markdown(f"<div style='font-size:42px;text-align:center'>{p.get('emoji') or '💍'}</div>",
                            unsafe_allow_html=True)
            st.markdown(f"**{p['name']}**")
            st.caption(f"عيار {p['karat']} • {p['weight']} جرام")
            st.markdown(f"**{p['price']:,.0f} ج.م**")
            if p.get("url"):
                st.link_button("شوف المنتج", p["url"], width="stretch")
            elif st.button("عايز أعرف أكتر", key=f"more_{p['id']}_{len(st.session_state.messages)}",
                           width="stretch"):
                st.session_state.pending = f"عايز أعرف أكتر عن {p['name']}"
                st.rerun()


# ---------------- عرض المحادثة ----------------
for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="💍" if m["role"] == "assistant" else None):
        st.markdown(m["content"])
        render_cards(m.get("products"))

if len(st.session_state.messages) == 1:
    cols = st.columns(4)
    for c, t in zip(cols, ["عايز هدية لمراتي", "ميزانيتي ٣٠ ألف", "أحسن حاجة للادخار؟", "دبلة للجواز"]):
        if c.button(t, width="stretch"):
            st.session_state.pending = t
            st.rerun()

prompt = st.chat_input("اكتب رسالتك هنا...") or st.session_state.pending
st.session_state.pending = None

if prompt:
    if not api_key:
        st.info("حط مفتاح OpenRouter في الشريط الجانبي الأول 👈")
        st.stop()
    st.session_state.messages.append({"role": "user", "content": prompt, "products": []})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant", avatar="💍"):
        final = {}

        def gen():
            for kind, val in stream_chat(st.session_state.messages, api_key=api_key,
                                         model=model, base_url=base_url):
                if kind == "delta":
                    yield val
                else:
                    final.update(val)

        try:
            st.write_stream(gen())
            st.session_state.messages.append(
                {"role": "assistant", "content": final["reply"], "products": final["products"]})
            render_cards(final["products"])
        except Exception as e:  # noqa: BLE001
            st.session_state.messages.pop()  # نشيل رسالة العميل الفاشلة
            st.error(f"حصلت مشكلة في الاتصال بالموديل: {e}")
