# بلونا یک

صفحهٔ محصول یک یخچال خیالی، ساخته‌شده با فیلمی سه‌بعدی که با اسکرول جلو و عقب می‌رود. ایدهٔ کار ساده است: شب، تنها چراغ روشن خانه یخچال است.

**نسخهٔ زنده:** https://bazdaramir.github.io/bellona-fridge/

![ماشین در نور استودیو](docs/shot-1.jpg)
![لایه‌های باز شدهٔ یخچال](docs/shot-2.jpg)
![بخش «روشنش کن» روی گوشی](docs/shot-3.jpg)

## این پروژه چیست
- یخچال، خوراکی‌ها، نور، مه و یخ در Blender ساخته و با Cycles رندر شده‌اند. در صفحه هیچ مدل سه‌بعدی زنده‌ای اجرا نمی‌شود؛ مرورگر فریم‌ها را روی canvas می‌کشد.
- فیلم برای صفحهٔ پهن و گوشی دو دوربین جدا دارد.
- در بخش «روشنش کن» درها، کشو، دما، یخ و نمای داخل واقعاً کار می‌کنند؛ با لمس، موس، صفحه‌کلید یا دکمه.
- برند، محصول و سفارش نمایشی‌اند. فرم سفارش چیزی نمی‌فرستد و هر عدد قطعی‌نشده برچسب «نمونه» دارد.

## اجرا
Node.js نسخهٔ ۲۲ یا بالاتر لازم است.

```bash
cd web
npm install
npm run dev
```

ساخت نسخهٔ نهایی و دیدن آن:

```bash
npm run build
npm run preview
```

آزمون‌ها و عکس‌ها Chrome نصب‌شده را به کار می‌گیرند و باید `npm run preview` در حال اجرا باشد:

```bash
npm run check
npm run shots
```

همهٔ متن‌ها در `web/src/content.fa.json` است.

## رندر دوباره
به Blender 4.2 LTS نیاز دارد. `BLENDER` را برابر مسیر برنامه بگذارید و از ریشهٔ پروژه اجرا کنید:

```bash
node film/fetch.mjs
$BLENDER -b --factory-startup -P film/mist.py
$BLENDER -b --factory-startup -P film/ice.py
$BLENDER -b --factory-startup -P film/render.py -- build
bash film/render_all.sh
$BLENDER -b film/build/bellona.blend -P film/track.py
cd web && npm run frames && npm run build
```

`render_all.sh` فریم‌های آماده را رد می‌کند؛ هر وقت قطع شد دوباره اجرایش کنید.

<!--numbers-->

## پوشه‌ها
| پوشه | محتوا |
|---|---|
| `film/` | اسکریپت‌های مدل، متریال، نور، شبیه‌سازی، حرکت و رندر |
| `web/` | سایت و فریم‌های نهایی |
| `assets/` | طرح حروف وزیرمتن و نتیجهٔ شبیه‌سازی یخ |

منابع بیرونی در [CREDITS.md](CREDITS.md) آمده‌اند. تصویر خام رندرها و فایل‌های دانلودی در مخزن نیستند.
