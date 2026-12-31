[<kbd>انگریزی</kbd>](./README.md)

# وائت بورڈ (whiteboard)
سادہ وائت بورڈ جو برائوزر (browser) میں چلتا ہے۔

<!-- نیچے والی فہرست کو نہ ہاتھ لگانا۔ نئی عنوان کے لیے "ڈاک ٹاک" کا کمانڈ استعمال کرنا -->
<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

- [خوبیاں](#%D8%AE%D9%88%D8%A8%DB%8C%D8%A7%DA%BA)
- [بنانا](#%D8%A8%D9%86%D8%A7%D9%86%D8%A7)
- [انحصار](#%D8%A7%D9%86%D8%AD%D8%B5%D8%A7%D8%B1)
- [لائسنس (license)](#%D9%84%D8%A7%D8%A6%D8%B3%D9%86%D8%B3-license)

<!-- END doctoc -->

# خوبیاں
اِس پر کام ابھی بھی ہو رہا ہے، یعنی نئی خصوصیات ابھی آئے گے۔

| خصوصیت | کمپیوٹر | موبائل فون |
| ------- | ------- | ----------- |
| قلم بڑا کرنا | اوپر کی طرف اسکرول (scroll) کر کے | چوٹکی دے کر |
| قلم کا رنگ بدلنا |  | یو۔ائی۔ سے، جو خاکی دائرے کو کلک (click) کرنے سے آگے آتا ہے۔ |
| پچھلے عمل کو واپس کروانا | کنٹرول + زی | دو انگلیوں سے کلک کرنا |
| واپس آگے جانا | کنٹرول + شفٹ + زی | تین انگلیوں سے کلک کرنا |
| قلم کے بجاے ربر استعمال کرنا | ای کو دبانا |  چار انگلیوں سے کلک کرنے سے |
| پوری اسکرین (screen) کو مٹانا | بیک اسپیس (backspace) یا دلیت (delete) | تین انگلیوں کے ساتھ سوائپ (swipe) کرنے سے |
| اسکرین پر لکھنا | اسکرین کو دو دفعہ کلک کرنا | کوئی نہیں |
| تسویر کو اسکرین پر لگانا | فائل برائوزر (file browser) سے تسویر کو اسکرین میں گھسیٹ کر لے آنا | کوئی نہیں |

نئے اشیوز (issues) کھولنے یا نئے خوبیوں کو آگے پیش کرنے کی حوصلہ افزائی ہے، با الخصوص موبائل فون سے تعلق کیوں کہ میرے لیے اِس کو موبائل فوں کے لیے دیویلپ (develop) کرنا مشکل ہے۔

# بنانا
حالاں کہ اِس کو پہلے سے [کوڈ برگ پیجز (Codeberg Pages)](https://docs.codeberg.org/codeberg-pages/) کے ذریعہ [آنلائن موجود](https://mahacodes.codeberg.page/whiteboard/) ہونا چاہیے، یہ کوئی اور مشین پہ بھی چل سکتا ہے۔

پہلے، `cd` کر کے اپنے [فولڈر (folder)](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository) جائے، پھر `pygbag` کے ساتھ بنائے اور http://localhost:8000 میں نتیجہ دیکھیں۔

```bash
python -m pygbag whiteboard
```

وہی کمانڈ (command) [یو۔وی۔](https://docs.astral.sh/uv/pip/environments/) کے ساتھ:
```bash
uv run python -m pygbag whiteboard
```

> اگر یہ برائوزر میں اِس تنبیہہ کے ساتھ بس لوڈ (load) ہی کر رہا ہو، تو اِس کا حل شاید ایڈمن پرمیشنز (admin permissions) کے ساتھ پھر سے بنانے سے ہو سکتا ہے: `WARNING: wasm mimetype unsupported on that system, trying to correct`۔

> اگر برائوزر میں اسکرین کی عجیب چوڑائی یا اونجائی ہو، تو ریفریش (refresh) کرے۔ 

یہ نہ صرف برائوزر کے ذریعہ، بلکہ اپنے آپ آیپ (app) کی صورت میں استعمال ہو سکتا ہے۔ بس [`./whiteboard/main.py`](./whiteboard/main.py) کو چلائے۔

"مجھے اپنے دوسرے کمپیوٹر سے وہی پیج کو دیکھنا ہے، وہی وائی۔فائی۔ کے ساتھ": اپنا ائی۔پی۔وی۔فور۔ ایڈرس کو بائنڈ (ipv4) ایڈرس بنائے اور معیاری پورٹ 8000 کو دیکھے (`http://ایڈرس:8000`)۔

# انحصار
* اسکرین پر ڈرائنگ کرنے کے لیے، `pygame-ce`۔
* برائوزر میں چلانے کے لیے، [`pygbag`](https://pygame-web.github.io/wiki/pygbag/)۔
```
├── pygame-ce v2.5.8
└── pygbag v0.9.3
```
# لائسنس (license)
[ادھر]() پوری جی۔پی۔ایل۔وی۔تھری۔  (gplv3) لائسنس پڑھیے۔

فاویکون (favicon) [کے۔پیکس۔ (KPix)](https://codeberg.org/krush62/KPix) سے بنا ہوا ہے [(جی۔ایچ۔)](https://github.com/krush62)۔
