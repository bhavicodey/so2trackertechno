# 🌋 SO₂ Sentinel

Real-time sulfur dioxide monitoring from Sentinel-5P satellite data,
powered by Google Earth Engine and Twilio SMS alerts.

---

## ✨ Features

- **Sentinel-5P / TROPOMI** SO₂ column data via Google Earth Engine
- Interactive **time-series chart** with threshold line and danger markers
- **Spatial map** of mean SO₂ concentration over your AOI
- **Level gauge** and statistics (mean, peak, % days exceeding threshold)
- **Twilio SMS** alert if mean SO₂ exceeds your custom threshold
- Fully configurable: lat/long, radius, date range, threshold

---

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Google Earth Engine setup

1. Sign up at https://earthengine.google.com/
2. Create a Cloud project in Google Cloud Console
3. Enable the Earth Engine API for that project
4. Create a **Service Account**, grant it the *Earth Engine Resource Viewer* role
5. Download a JSON key for the service account
6. In the app sidebar, paste your **Project ID** and the **JSON key content**

### 3. Twilio setup (optional — for SMS alerts)

1. Create a free account at https://www.twilio.com/
2. Get a phone number from the Twilio console
3. Copy your **Account SID**, **Auth Token**, and **From Number**
4. Enter them in the sidebar along with your **To Number**

### 4. Run the app

```bash
streamlit run app.py
```

---

## 🛰 Data Source

| Field | Detail |
|---|---|
| Dataset | `COPERNICUS/S5P/OFFL/L3_SO2` |
| Band | `SO2_column_number_density` |
| Units | mol/m² |
| Resolution | ~5 km (TROPOMI) |
| Latency | ~1–2 days |

---

## 📐 Alert Logic

```
mean SO₂ over AOI  >  threshold  →  badge turns RED + SMS button activates
mean SO₂ over AOI  >  0.5×threshold  →  badge turns YELLOW (moderate)
mean SO₂ over AOI  ≤  0.5×threshold  →  badge turns GREEN (safe)
```

Default threshold: **0.002 mol/m²**
(typical background ~0.0003–0.0008 mol/m²; volcanic/industrial > 0.005 mol/m²)

---

## 📁 Project Structure

```
so2_detector/
├── app.py            # Main Streamlit application
├── requirements.txt  # Python dependencies
└── README.md         # This file
```
