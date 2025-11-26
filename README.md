## AI Food Price Intelligence System

यह प्रोजेक्ट एक AI-ड्रिवन फूड प्राइस इंटेलिजेंस प्लेटफॉर्म का डेमो स्ट्रक्चर है जो:

- रियल-टाइम (या डेमो डेटा) के आधार पर Zomato और Swiggy की कीमतें कम्पेयर करता है
- ML मॉडल्स (ARIMA / Prophet / LSTM – यहाँ placeholder) से प्राइस प्रेडिक्शन दिखाता है
- लोकेशन-बेस्ड रिज़ल्ट और रिकमेंडेशन दिखाता है
- लॉगिन/साइनअप, सर्च, कार्ट और डिप-लिंक रीडायरेक्ट फ्लो सपोर्ट करता है (डेमो लेवल)

### फोल्डर स्ट्रक्चर

- `frontend/` – HTML, CSS, JavaScript UI
- `backend/` – Django API सर्वर
- `ml_models/` – ML प्रेडिक्शन के लिए placeholder मॉडल्स और सर्विस

### जल्दी रन करने के स्टेप्स (डेव / डेमो)

1. Python वर्चुअल env बनाएं और dependencies इंस्टॉल करें:

```bash
cd backend
pip install -r requirements.txt
```

2. Django migrations और सर्वर रन करें:

```bash
python manage.py migrate
python manage.py runserver
```

3. `frontend/index.html` को ब्राउज़र में ओपन करें (या किसी static सर्वर से serve करें) और API URL को ज़रूरत के हिसाब से `frontend/app.js` में बदलें।

> नोट: Zomato/Swiggy scraping, असली ML मॉडल ट्रेनिंग और प्रोडक्शन सिक्योरिटी इस skeleton में simplified/mocked है ताकि आप जल्दी से स्ट्रक्चर समझ कर बाद में इसे असली डेटा और मॉडल से रिप्लेस कर सकें।


