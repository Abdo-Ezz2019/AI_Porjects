# شات بوت مبيعات الذهب (Python)

## تشغيل الديمو على Streamlit (OpenRouter)
```bash
python -m venv venv && source venv/bin/activate      # ويندوز: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # وحط مفتاح OpenRouter في LLM_API_KEY (أو اكتبه في الشريط الجانبي)
streamlit run app.py
```
تقدر كمان ترفعه مجاناً على Streamlit Community Cloud: ارفع المشروع على GitHub، وحط `LLM_API_KEY` في Secrets.

## الملفات
- `app.py`: واجهة الديمو (Streamlit).
- `chatbot_core.py`: البرومبت + الاتصال بالموديل (مشترك بين الديمو وموقعكم).
- `db.py`: ربط الداتا بيز (الديمو بيقرأ من `products.json`).
- `api.py` + `public/chatbot.js`: الخدمة والويدجت اللي بيتركبوا على الموقع.
- **`INTEGRATION.md`: شرح ربط الشات بوت بالموقع (للديفيلوبر).**

## إخفاء الـ API Key
- محلياً: المفتاح في ملف `.env` (متضاف لـ `.gitignore` فمش بيترفع على GitHub).
- على Streamlit Cloud: المفتاح في **Secrets** (شوف `.streamlit/secrets.toml.example`).
- على سيرفر/Docker: متغيرات بيئة (`--env-file .env`).
- لو المفتاح اتسرّب أو اترفع بالغلط: امسحه من لوحة OpenRouter فوراً واعمل مفتاح جديد.
- ديمو عام؟ حط `APP_PASSWORD` عشان محدش غريب يستهلك رصيدك.
