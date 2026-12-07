# Mənzil qiymətinin proqnozlaşdırılması

İstifadəçi React formasında şəhəri, sahəni, yataq və hamam otaqlarının sayını daxil edir. ASP.NET Core Web API sorğunu FastAPI-yə ötürür. FastAPI `model.pkl` faylından öyrədilmiş modeli yükləyir və proqnozlaşdırılan qiymət React-də AZN ilə göstərilir.

| Hissə | Texnologiya | Funksiya |
| --- | --- | --- |
| Model | pandas, scikit-learn | Verilənləri oxuyur, modeli öyrədir və saxlayır |
| ML servisi | FastAPI | Şəhər siyahısı və qiymət proqnozu verir |
| Vasitəçi API | ASP.NET Core Web API | React sorğularını FastAPI-yə ötürür |
| İnterfeys | React, Vite | Dörd sahəni qəbul edir və qiyməti göstərir |

## İşə salmaq

Python 3.12, .NET 8 SDK və Node.js 22 tələb olunur. Aşağıdakı üç bloku layihənin ana qovluğundan başlayan ayrı terminallarda icra et.

**Terminal 1 — modeli öyrət və FastAPI-ni aç**

```powershell
cd ml
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe train.py
.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

Linux/macOS-da `.venv\Scripts\python.exe` yerinə `.venv/bin/python` istifadə et. FastAPI Swagger səhifəsi [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) ünvanındadır.

**Terminal 2 — ASP.NET Core API-ni aç**

```powershell
cd api
dotnet run --urls http://127.0.0.1:5080
```

**Terminal 3 — React tətbiqini aç**

```powershell
cd web
npm ci
npm run dev
```

Terminalda göstərilən Vite ünvanını aç. Standart ünvan [http://localhost:5173](http://localhost:5173)-dür.

## Məlumat dəsti

Layihə ilə göndərilən `ml/data/housing_az_sqm_azn.csv` faylında 26 şəhər üzrə 240 qeyd və 5 sütun var. Faylda boş xana və təkrarlanan sətir yoxdur.

| Sütun | Mənası |
| --- | --- |
| `City` | Şəhər |
| `Sqm` | Sahə (m²) |
| `Bedrooms` | Yataq otaqlarının sayı |
| `Bathrooms` | Hamam otaqlarının sayı |
| `PriceAZN` | Faktiki qiymət (AZN), modelin hədəfi |

## Modelin yoxlanması

Model şəhəri one-hot encoding ilə kodlaşdırır və sahə, yataq otaqları və hamam otaqlarının sayı ilə birlikdə xətti reqressiyaya ötürür. Hədəf `PriceAZN` sütunudur. Modelin keyfiyyəti 192 təlim və 48 test qeydi ilə ölçülür. Qiymətləndirmədən sonra model 240 qeydin hamısında yenidən öyrədilir və `model.pkl` kimi saxlanılır.

| Göstərici | Test nəticəsi |
| --- | ---: |
| MAE — orta mütləq xəta | 17 796.30 AZN |
| R² — determinasiya əmsalı | 0.8686 |

FastAPI-də `Baku`, `95` m², `3` yataq otağı və `2` hamam otağı ilə sınaq proqnozu **225 761.60 AZN** oldu. Naməlum şəhər və sıfır sahə üçün servis HTTP 422 qaytardı.

Brauzer sınağında React formasında **Predict** düyməsinə basıldıqda sorğu ASP.NET Core və FastAPI vasitəsilə tamamlandı və qiymət ekranda AZN ilə göstərildi.
