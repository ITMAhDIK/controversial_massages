# پیام‌ها و بحث‌های اینترنتی — پروژه داده‌کاوی متن

پیاده‌سازی پایتونی پروژه دوم درس پردازش متن بر اساس صورت پروژه PDF.

## محتویات کامل
فایل [project_bundle.zip](./project_bundle.zip) شامل سورس کد، تنظیمات، تست‌ها، نوت‌بوک و راهنمای کامل است. آن را دریافت و در یک پوشه استخراج کنید.

## اجرا
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-embeddings.txt
python run_analysis.py
pytest -q
```

در اجرای نخست، داده از Hugging Face در `data/raw/train.csv` دریافت می‌شود. مدل Sentence Transformers نیز در اجرای نخست دانلود خواهد شد. اگر دسترسی به مدل ممکن نباشد:
```bash
python run_analysis.py --offline-embeddings
```

خروجی‌ها شامل BoW، TF-IDF، LDA با K=5 و K=8، LDAvis، Document Embedding، شباهت اسناد، t-SNE، ارزیابی Logistic Regression با Cross-Validation گروهی و گزارش فارسی HTML هستند.

**توجه:** دیتاست تحت مجوز CC BY-NC 4.0 است؛ جزئیات انتساب و محدودیت استفاده در `DATASET_LICENSE.md` داخل فایل ZIP آمده است.
