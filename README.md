# Wildlife Safety Management System (WSMS)

A prototype web application for bird image classification and wildlife-related record management in an airport environment. This project was developed as an individual graduation project.

> **Project status:** Academic prototype for demonstration only. It is not an operational airport safety system and must not be used to make real-world aviation, wildlife-control, or safety decisions.

## Overview

The application combines a browser-based frontend, a Flask data-management backend, and a separate Flask API for bird image classification.

### Main features

- **Bird image classification:** accepts an image and returns a predicted bird class with a confidence score using a TensorFlow/Keras model based on MobileNetV2.
- **Wildlife observations (PL1):** create, view, and delete observation records.
- **Nest records (PL2):** create, view, and delete bird-nest records.
- **Mitigation records (PL4):** record mitigation measures and outcomes.
- **Bird-strike reports (PL5):** create, view, and delete incident records.
- **Summary endpoint:** returns record counts for the four record categories.
- **Excel export:** exports records into separate worksheets.
- **GIS and dashboard views:** provide map and chart interfaces. Their current markers and chart values are illustrative demonstration data.

## Screenshots

The interface is in Vietnamese. All records shown are sample data.

**Field record page.** After a photo is chosen, the classification API fills in the species and shows a confidence score. The photo used here comes from the project's own image set, so this score does not measure accuracy.

![Field record page with the predicted species filled in](docs/record-page.png)

**Dashboard page.** The record counts come from the backend. The chart uses fixed demonstration values.

![Dashboard page with record counts and a line chart](docs/dashboard-page.png)

## Technology stack

| Area | Technologies |
|---|---|
| Backend | Python, Flask, Flask-CORS |
| Database | SQLite |
| Image classification | TensorFlow, Keras, MobileNetV2, NumPy, Pillow |
| Data processing and Excel | Pandas, OpenPyXL |
| Frontend | HTML, CSS, JavaScript |
| Mapping and visualization | Leaflet, OpenStreetMap, Chart.js |
| Dataset utility | Requests, iNaturalist API |

## Bird classification

The training script uses MobileNetV2 with transfer learning. Images are resized to **224 × 224** pixels and normalized before inference. The API returns a class label and confidence score.

The inference API currently defines the following class labels:

`bo_nong`, `boi_ca`, `chao_mao`, `chim_en`, `chim_go_kien`, `chim_sao`, `chim_se`, `dieu_hau`, `mong_bien`, `qua`.

The repository includes `bird_vn_10_loai.h5` and a sample image `test.jpg`. The training dataset is not included. Model accuracy and generalization have not been independently benchmarked in this repository. Before relying on predictions, confirm that the class-index order used during training matches the class list in the inference API.

## Repository structure

```text
.
├── backend/                   # Flask API and data-management components
├── docs/                      # Screenshots used in this README
├── frontend/                  # Browser interface
├── api.py                     # Bird image-classification API (port 5000)
├── bird_vn_10_loai.h5         # Trained model used by the inference API
├── download_inaturalist.py    # Utility for downloading candidate image data
├── predict.py                 # Local prediction example (uses test.jpg)
├── test.jpg                   # Sample image for local prediction
├── train.py                   # MobileNetV2 training script
├── WSMS_Report.xlsx           # Demonstration report workbook with sample data
├── requirements.txt           # Python dependencies
└── README.md
```

## Local setup

Use a Python version compatible with the TensorFlow version available for your operating system.

### 1. Create an environment and install dependencies

```bash
python -m venv .venv
```

On Windows:

```powershell
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

The included model was saved with Keras 2, which current TensorFlow versions no longer load by default. For this reason `requirements.txt` includes `tf-keras`, and `api.py`, `predict.py` and `train.py` set `TF_USE_LEGACY_KERAS=1`.

### 2. Start the data-management backend

From the repository root:

```bash
python backend/app.py
```

The backend is configured to listen on `http://127.0.0.1:5001`. It uses SQLite. Make sure the database and required tables are initialized before using the record-management endpoints.

### 3. Start the bird-classification API

The API loads `bird_vn_10_loai.h5` from the repository root:

```bash
python api.py
```

The inference endpoint is:

```text
POST http://127.0.0.1:5000/predict
```

Send a multipart form request with the image under the field name `image`.

### 4. Serve the frontend

In a separate terminal:

```bash
python -m http.server 5500 --directory frontend
```

Open `http://127.0.0.1:5500` in a browser. The frontend is configured for local development and expects the backend services at the localhost addresses above.

### 5. Train the model (optional)

The training script expects a local `dataset/` folder with one subfolder per class. The dataset is intentionally not included in this repository.

```bash
python train.py
```

The script saves the trained model as `bird_vn_10_loai.h5` in the repository root. Do not overwrite the committed model unless you intend to update the inference model as well.

## Data-management API routes

The Flask data-management backend exposes the following routes:

| Method | Route | Purpose |
|---|---|---|
| GET, POST | `/pl1` | List or create observation records |
| DELETE | `/pl1/<id>` | Delete an observation record |
| GET, POST | `/pl2` | List or create nest records |
| DELETE | `/pl2/<id>` | Delete a nest record |
| GET, POST | `/pl4` | List or create mitigation records |
| DELETE | `/pl4/<id>` | Delete a mitigation record |
| GET, POST | `/pl5` | List or create bird-strike reports |
| DELETE | `/pl5/<id>` | Delete a bird-strike report |
| GET | `/report/summary` | Return record counts |
| GET | `/export/report/excel` | Export records to an Excel workbook |

The bird-classification API exposes `POST /predict`.

## Demo data and limitations

- `WSMS_Report.xlsx` is a **demonstration workbook** containing sample data, not an official report and not operational ACV data.
- GIS markers and dashboard chart values are illustrative. They should not be interpreted as live airport observations or risk assessments.
- The project is a prototype. Authentication, role-based access control, production-grade input validation, secure CORS configuration, deployment hardening, and operational monitoring are not implemented to production standards.
- Flask debug mode and permissive CORS settings are intended only for local development. Do not expose these settings on a public production server.
- Check the licence and attribution requirements of images obtained from iNaturalist before redistributing them.

## Disclaimer

WSMS is an academic prototype for demonstration and learning. It is not certified, validated, or approved for operational use at any airport.
