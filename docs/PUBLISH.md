# نشر الموقع لعدد كبير من الزوار

الصفحة 3.1 ميجابايت بعد الضغط، ولا خادم وراءها ولا قاعدة بيانات. فالحد هو ما تسمح به الاستضافة من نقل البيانات.

| الاستضافة | الحد الرسمي | معناه لهذا الموقع |
|---|---|---|
| GitHub Pages | [100 جيجابايت في الشهر](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) حد مرن | قرابة 32 ألف تحميل كامل في الشهر، ثم قد يتوقف الموقع |
| Cloudflare | [طلبات الملفات الثابتة مجانية وبلا حد](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) | يناسب الأعداد الكبيرة |

وترسل Cloudflare أيضا ترويسات الأمان التي لا ترسلها GitHub Pages، ومنها منع وضع الموقع داخل موقع آخر.

## الخطوات، مرة واحدة

1. في GitHub افتح Settings ثم Secrets and variables ثم Actions، وأضف `CLOUDFLARE_API_TOKEN` (من Cloudflare: My Profile ثم API Tokens، بقالب Edit Cloudflare Workers) و `CLOUDFLARE_ACCOUNT_ID`.
2. افتح Actions واختر Publish the site واضغط Run workflow. يفحص الصفحة وينشرها ثم يفحصها وهي منشورة.

لا تكتب المفتاح في أي ملف هنا. المستودع عام.

التطبيقان لا يتأثران بشيء من هذا: الدروس كلها داخل الجهاز، والتلاوة وحدها من everyayah.com.
