# پیام‌ها و بحث‌های اینترنتی — پروژه داده‌کاوی متن

پیاده‌سازی پایتونی پروژه دوم درس پردازش متن بر اساس صورت پروژه PDF. پروژه شامل کد، تنظیمات، تست‌ها، نوت‌بوک و گزارش‌ساز فارسی است.

## بازسازی فایل‌های پروژه

برای نگهداری آرشیو در Git، بسته در هفت بخش Base64 داخل پوشه `bundle_parts/` قرار گرفته است. ابتدا مخزن را Clone کنید و از ریشه آن اجرا کنید:

```bash
python rebuild_bundle.py
```

اسکریپت SHA-256 آرشیو را بررسی می‌کند و پروژه کامل را در پوشه `internet_discussions_project/` استخراج می‌کند. اگر سیستم شما ویندوز است، همین دستور را در PowerShell یا CMD با Python نصب‌شده اجرا کنید.

## نصب و اجرا

```bash
cd internet_discussions_project
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
pip install -r requirements-embeddings.txt
python run_analysis.py
pytest -q
```

در اجرای نخست، CSV دیتاست در `data/raw/train.csv` از Hugging Face دریافت می‌شود و مدل Sentence Transformers نیز دانلود می‌شود. اگر دانلود مدل در دسترس نبود:

```bash
python run_analysis.py --offline-embeddings
```

در این وضعیت از TF-IDF + TruncatedSVD به‌عنوان fallback استفاده می‌شود و گزارش، این موضوع را صریحاً اعلام می‌کند؛ این جایگزین را نباید با embedding عصبی یکی دانست.

## دیتاست منتخب

**Twitter Conversations Sentiment Dataset — DataHive AI**

- منبع: https://huggingface.co/datasets/datahiveai/Twitter-Conversations-Sentiment-Dataset
- اندازه معرفی‌شده: 6,195 پیام در 2,660 رشته گفتگو
- برچسب‌ها: positive، negative و neutral؛ تعدادی پیام بدون برچسب هستند.
- فیلدهای مفهومی شامل متن، شناسه پیام و ارتباط پیام با ریشه/والد گفتگو هستند.
- مجوز اعلام‌شده: CC BY-NC 4.0؛ محدودیت استفاده غیرتجاری و انتساب باید رعایت شود.

داده خام در Git ثبت نمی‌شود و زمان اجرا دریافت می‌شود. جزئیات مجوز در `DATASET_LICENSE.md` داخل پروژه آمده است.

## موارد پوشش‌داده‌شده

1. پیش‌پردازش پایه و حذف نویزهای متن شبکه اجتماعی.
2. Bag of Words با فراوانی خام و TF-IDF با واژگان مشترک.
3. LDA با دو مقدار K=5 و K=8 و استخراج واژه‌های برتر موضوعات.
4. خروجی تعاملی LDAvis برای هر مقدار K.
5. Document Embedding با `all-MiniLM-L6-v2` و مسیر جایگزین مستندشده.
6. محاسبه شباهت کسینوسی و استخراج نزدیک‌ترین اسناد.
7. نقشه دوبعدی t-SNE.
8. مقایسه Logistic Regression روی سه بازنمایی با Cross-Validation گروهی بر اساس `root_id` برای جلوگیری از نشت گفتگو.
9. گزارش HTML فارسی شامل جدول معیارها، نمودارها، تفسیر و نتیجه‌گیری مبتنی بر نتایج واقعی اجرا.

## خروجی‌ها

با اجرای `python run_analysis.py` پوشه `outputs/` شامل این موارد ساخته می‌شود:

- `report_fa.html`: گزارش نهایی فارسی
- `figures/`: نمودار Count/TF-IDF، LDA، کلاس‌ها و t-SNE
- `lda_vis/`: صفحات تعاملی LDAvis
- `vectors/`: پیش‌نمایش و ماتریس‌های BoW، TF-IDF و embedding
- `tables/`: مقایسه Cross-Validation، تخصیص موضوع، اسناد مشابه و داده پاک‌سازی‌شده
- `models/`: طبقه‌بند نهایی ذخیره‌شده

## تست و CI

تست‌های محلی پروژه: **12 passed**. GitHub Actions در فایل `.github/workflows/project-ci.yml` ابتدا آرشیو را بازسازی می‌کند، سپس وابستگی‌های اصلی را نصب و تست‌ها را اجرا می‌کند.

## ملاحظات علمی

- LDA با شمارش خام واژه‌ها اجرا می‌شود، نه TF-IDF.
- بردارسازها و IDF در هر fold فقط روی بخش آموزش fit می‌شوند.
- تقسیم‌بندی گروهی تلاش می‌کند پیام‌های یک رشته گفتگو در train و validation پخش نشوند؛ اگر داده برای این کار کافی نباشد، برنامه خطا می‌دهد و بی‌صدا به تقسیم ردیفی مستعد leakage برنمی‌گردد.
- Macro-F1 در کنار Accuracy و Weighted-F1 گزارش می‌شود.
- t-SNE ابزار اکتشافی است و محورهای آن معنای مستقیم ندارند.
- برچسب معنایی موضوعات LDA باید از روی واژه‌های برجسته و اسناد نمونه تفسیر شود.

