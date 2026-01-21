# Flexbone OCR API

A high-performance OCR (Optical Character Recognition) API built with [FastAPI](https://fastapi.tiangolo.com/) and [Google Cloud Vision](https://cloud.google.com/vision). This service allows you to extract text from images and documents using Google's advanced machine learning models.

## Features

- **Text Extraction**: Extract plain text from images (`/extract-text`).
- **Document Text Detection**: Optimized for dense text and documents (`/extract-text-document`).
- **Confidence Scores**: Returns confidence levels for detections.
- **FastAPI Documentation**: Interactive Swagger UI for testing endpoints.

## Prerequisites

- [Python 3.9](https://www.python.org/downloads/) or higher
- A Google Cloud Platform (GCP) project with the **Cloud Vision API** enabled.
- A GCP Service Account with the `Cloud Vision API User` role.
- A service account JSON key file for authentication.

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/hamimul/flexbone-coding-challange.git
cd flexbone-coding-challange
```

### 2. Set up a Virtual Environment

It is recommended to use a virtual environment to manage dependencies locally.

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
.\venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables (GCP Credentials)

The application requires authentication with Google Cloud services. You must set the `GOOGLE_APPLICATION_CREDENTIALS` environment variable to point to your service account key file.

1.  **Download Key**: Download your Service Account Key (JSON file) from the Google Cloud Console.
2.  **Save Key**: Save it in your project directory (e.g., as `service_account_key.json`).
    > **⚠️ IMPORTANT**: Do not commit this file to version control. Add it to your `.gitignore`.
3.  **Set Variable**:

**Linux/macOS:**
```bash
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/service_account_key.json"
```

**Windows (PowerShell):**
```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\your\service_account_key.json"
```

## Running the Application

You can start the server using Python or Uvicorn directly.

**Using Python:**
```bash
python main.py
```

**Using Uvicorn (with hot reload):**
```bash
uvicorn main:app --reload --port 8080
```

The API will be available at `http://localhost:8080`.

## Testing

### Interactive API Docs (Swagger UI)

The easiest way to test the API is using the built-in Swagger UI.
1.  Start the application.
2.  Open your browser to: [http://localhost:8080/docs](http://localhost:8080/docs)
3.  Click on an endpoint (e.g., `/extract-text`), click **Try it out**, upload an image, and click **Execute**.

### Using cURL

You can also test the endpoints using `curl` from your terminal. Ensure you have an image file (e.g., `samples/test.jpg`) ready.

**1. Extract Text (General OCR)**
```bash
curl -X POST -F "image=@samples/test.jpg" http://localhost:8080/extract-text
```

**2. Extract Document Text (Dense Text)**
```bash
curl -X POST -F "image=@samples/test.jpg" http://localhost:8080/extract-text-document
```

**Successful Response Example:**
```json
{
  "success": true,
  "text": "Extracted text content...",
  "confidence": 0.98,
  "processing_time_ms": 120,
  "text_annotations_count": 5,
  "detection_type": "TEXT_DETECTION"
}
```

## Deployment (Docker)

To build and run the application using Docker:

1.  **Build the image:**
    ```bash
    docker build -t flexbone-ocr .
    ```

2.  **Run the container:**
    You need to mount your GCP credentials into the container.
    ```bash
    docker run -p 8080:8080 \
      -e GOOGLE_APPLICATION_CREDENTIALS=/app/key.json \
      -v $(pwd)/service_account_key.json:/app/key.json \
      flexbone-ocr
    ```

## Live Demo

**Base URL:** `https://flexbone-coding-challange-432270429854.asia-south1.run.app`
**API Docs:** `https://flexbone-coding-challange-432270429854.asia-south1.run.app/docs`
