Salfi store demo catalog (Derna, Libya). Data for the Salfi Android app.

## النسخ الاحتياطية والرجوع لنسخة سابقة

### نسخة ما قبل المحادثة — v3.1 (versionCode 22)

- **الفرع في هذا المستودع:** `backup/pre-chat-v3.1` — نسخة ثابتة من محتوى المستودع (اللوحة + سكربتات الإشعارات) قبل أي شغل على نظام المحادثة.
- **كود التطبيق كامل (Android):** ملف مضغوط على درايف في مجلد «أكواد التطبيقات»
  https://drive.google.com/file/d/1ET2DuQB3iC7oovpEOyWcyiqvs6v_c44_/view
  sha256: `292c2894b0d589c0a732dec71cff2b84e1216c01ec1d9f6c91781242528cd577`
- **ملف APK المنشور:** https://github.com/ayman5346755-debug/salfi/releases/tag/v3.1
  sha256: `40b95d03402dc937e0391d6866e103ec7b360ae773701e16480841e81d64c7c5`
- **مفتاح التوقيع (keystore):** موجود في درايف باسم `salfi-release-keystore.jks` (مش داخل الـzip لأسباب أمنية). التوقيع بنفس الشهادة `5E:39:95:EC:27:E2:3A:A1:3F:08:D8:31:72:61:30:B2:E0:E1:27:D8:AE:AE:BB:ED:E1:FA:D1:CA:2C:45:60:90`.

### كيف ترجع للنسخة دي لو حصلت مشكلة

1. **اللوحة/المستودع:** من صفحة الفروع اختار `backup/pre-chat-v3.1`، أو من الطرفية:
   `git fetch origin && git checkout backup/pre-chat-v3.1` — وتقدر تعمل منه فرع جديد أو PR لـ main.
2. **كود التطبيق:** نزّل الـzip من اللينك فوق، فك الضغط، وابنِ بنفس الـ keystore بالأمر المعتاد (`gradle :app:assembleRelease` مع متغيرات `SALFI_KEYSTORE` و`SALFI_STORE_PASS`).
3. **الرجوع للناس:** لو النسخة الجديدة فيها مشكلة، انشر APK مبني من وسم `v3.1` على GitHub Releases — التحديث بيرجع تلقائيًا لأن versionCode 22.
4. **Firebase:** إعدادات المشروع (المصادقة وقاعدة البيانات) مستقلة عن الكود؛ لو احتجت إيقاف المحادثة مؤقتًا من غير الرجوع للكود، اقفل قواعد القراءة/الكتابة في Realtime Database.
Salfi store demo catalog (Derna, Libya). Data for the Salfi Android app.
