# হিসাব — Expense Manager (Android)

অফলাইন বাংলা এক্সপেন্স ম্যানেজমেন্ট অ্যাপ — মোট ব্যালেন্স, মাসিক আয়/ব্যয়/সঞ্চয়,
Cash–Bank–bKash–Nagad–Rocket ওয়ালেট, ক্যাটাগরি বাজেট, রিপোর্ট, ওয়ালেট ট্রান্সফার,
CSV import/export। সব ডেটা ফোনের ভেতরেই থাকে (localStorage), কোনো সার্ভার লাগে না।

Capacitor দিয়ে বানানো। প্রতিবার main-এ push হলে GitHub Actions APK বানিয়ে
Release-এ attach করে দেয় — Release থেকে `hisab.apk` ডাউনলোড করে ফোনে install
করলেই চলবে।
