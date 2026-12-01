# StructOCR Python SDK

Official Python client for the [StructOCR API](https://structocr.com/developers?utm_source=pypi&utm_medium=readme&utm_campaign=sdk).

Extract validated, structured JSON from 22 document & verification endpoints — spanning identity & KYC (US/Canadian front+back driver license verification, PDF417 barcodes, driver licenses, passports, travel visas, proof of address, national IDs, health insurance cards), general documents (multi-page PDF table/JSON extraction, Image to Excel), vehicles & insurance (VIN, VIN Pro vehicle decode, license plates, vehicle registrations including Saudi Istimara & UAE Mulkiya, auto insurance cards), finance (multi-page PDF invoices, receipts), and logistics (bills of lading, shipping containers, weighbridge tickets, ATM cassettes, boat HINs). One method call per document, zero template training, pay-as-you-go credits that never expire.

## Get a free API key

1. [Create an account](https://structocr.com/register?utm_source=pypi&utm_medium=readme&utm_campaign=sdk). New accounts get **200 permanent free credits** (50 full driver license verifications or 100 two-credit document scans), with no credit card required.
2. Copy your key from **API Keys** in the dashboard.
3. Optionally test any endpoint on a sample document in the [Playground](https://structocr.com/dashboard/playground?utm_source=pypi&utm_medium=readme&utm_campaign=sdk) before writing code.

After the free credits, packs start at **$5 for 500 credits** down to **$99 for 17,000 credits** (`$0.00582–$0.0100/credit`), with **$0 monthly subscription** and non-expiring credits. Failed requests, failed PDF pages, and unreadable HTTP 422 barcodes are automatically refunded.

| Tier | Credits | Cost / Scan (Pro – Mini) | Cost / 1,000 Scans (USD) | Covered Endpoints |
| --- | --- | --- | --- | --- |
| Standard | 1 | $0.0058 – $0.0100 | **$5.82 – $10.00** | Standard Receipt, VIN, Container (ISO 6346), License Plate, Marine HIN, ATM Cassette |
| Advanced | 2 | $0.0116 – $0.0200 | **$11.65 – $20.00** | PDF Extract (per page, Zero Retention), Image to Excel (Zero Retention), Passport, National ID, Driver License, PDF417 (Zero Retention), Health Card, Visa, Proof of Address, Vehicle Registration, Auto Insurance, Weighbridge, VIN Pro, Enhanced Receipt |
| Complex | 3 | $0.0175 – $0.0300 | **$17.47 – $30.00** | Multi-Page PDF Invoice (up to 5 pages), Bill of Lading |
| Verification | 4 | $0.0233 – $0.0400 | **$23.29 – $40.00** | US/Canada Driver License Front + Back PDF417 Verify (Zero Retention) |

See [full pricing & comparisons](https://structocr.com/pricing?utm_source=pypi&utm_medium=readme&utm_campaign=sdk).

## Supported documents & endpoints

| Document / Workflow | Method | Credits | Zero Retention | Try it |
| --- | --- | --- | --- | --- |
| US/Canada driver license verify (front OCR + back PDF417) *(New)* | `verify_driver_license` | 4 | Yes | [Try it](https://structocr.com/solutions/driver-license-verification-api?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| PDF table & JSON extraction (up to 20 pages) *(New)* | `extract_pdf` | 2 / page | Yes | [Try it](https://structocr.com/tools/pdf-table-extractor?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try) |
| Image to Excel table extraction *(New)* | `image_to_excel` | 2 / image | Yes | [Try it](https://structocr.com/tools/image-to-excel?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try) |
| US/Canada driver license PDF417 barcode | `scan_driver_license_pdf417` | 2 | Yes | [Try it](https://structocr.com/tools/driver-license-pdf417-scanner?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try) |
| Driver license (front) | `scan_driver_license` | 2 | — | [Try it](https://structocr.com/products/driver-license-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Passport (MRZ + visual) | `scan_passport` | 2 | — | [Try it](https://structocr.com/products/passport-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| National ID card | `scan_national_id` | 2 | — | [Try it](https://structocr.com/products/national-id-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Health insurance card | `scan_health_card` | 2 | Yes | [Try it](https://structocr.com/products/health-card-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Proof of Address | `scan_proof_of_address` | 2 | Yes | [Try it](https://structocr.com/products/proof-of-address-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Travel visa (MRV-A/B & eVisa) | `scan_visa` | 2 | Yes | [Try it](https://structocr.com/products/visa-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| VIN | `scan_vin` | 1 | — | [Try it](https://structocr.com/products/vin-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| VIN Pro (VIN + vehicle details) | `scan_vin_pro` | 2 | — | |
| License plate | `scan_license_plate` | 1 | — | [Try it](https://structocr.com/products/license-plate-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Vehicle registration (Istimara, Mulkiya, global) | `scan_vehicle_registration` | 2 | — | [Try it](https://structocr.com/products/vehicle-registration-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Auto insurance card | `scan_auto_insurance` | 2 | — | [Try it](https://structocr.com/products/auto-insurance-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Invoice (multi-page PDF up to 5 pages) | `scan_invoice` | 3 | — | [Try it](https://structocr.com/products/invoice-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Receipt | `scan_receipt` | 1 (2 enhanced) | — | [Try it](https://structocr.com/products/receipt-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Shipping container (ISO 6346) | `scan_container` | 1 | — | [Try it](https://structocr.com/products/container-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Bill of Lading & freight | `scan_bill_of_lading` | 3 | — | [Try it](https://structocr.com/products/bill-of-lading-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| Weighbridge ticket | `scan_weighbridge_ticket` | 2 | — | [Try it](https://structocr.com/products/weighbridge-ticket-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |
| ATM cassette | `scan_atm_cassette` | 1 | — | |
| HIN (boat hull number) | `scan_hin` | 1 | — | [Try it](https://structocr.com/products/hin-ocr?utm_source=pypi&utm_medium=readme&utm_campaign=sdk_try#live-demo) |

Only successful requests are charged. Failed pages on `extract_pdf` / `image_to_excel` and unreadable back barcodes (`HTTP 422`) on `verify_driver_license` are automatically refunded.

## What's new in v1.9.0

- **`verify_driver_license(front, back, *, min_age=None)`** (`POST /v1/driver-license-verify`, 4 credits, strict Zero Data Retention) — Single-call US & Canadian front OCR + back AAMVA PDF417 cross-check, Document Discriminator (`DD` vs. `DCF`), expiry, and `18+`/`21+`/`min_age` verification. Back barcode decodes first; unreadable barcodes return HTTP 422 with `failed_side`/`capture_issue` and auto-refund all 4 credits. Card-level consistency check only (does not query DMV registries).
- **`extract_pdf(file, *, mode="auto", pages=None, schema=None, stitch_tables=None)`** (`POST /v1/pdf-extract`, 2 credits/succeeded page, strict Zero Data Retention) — Native `multipart/form-data` upload up to 10 MB / 20 pages with multi-page table stitching and optional custom schema extraction.
- **`image_to_excel(file, *, mode="tables", ...)`** (`POST /v1/image-to-excel`, 2 credits/image, strict Zero Data Retention) — Converts table photos and scanned sheets into deterministic `headers[]` and `rows[][]` arrays.
- **Native Apple HEIC/HEIF support** — Local format detection now accepts iPhone `HEIC`/`HEIF` images for `verify_driver_license`, `scan_driver_license_pdf417`, and standard image endpoints (while still rejecting unsupported formats such as AVIF before sending).

## Install

```bash
pip install --upgrade structocr
```

Python 3.7+ is required.

## Quick start

```bash
export STRUCTOCR_API_KEY="YOUR_API_KEY"
```

### Verify US/Canadian driver license (Front OCR + Back PDF417)

```python
from structocr import StructOCR, StructOCRError

client = StructOCR()

try:
    result = client.verify_driver_license(
        "./license-front.jpg",
        "./license-back.heic",
        min_age=21,
    )
    v = result["data"]["verification"]
    print(v["overall_status"], "DD/DCF:", v["dd_dcf_match"], "21+:", v["meets_min_age"])
except StructOCRError as err:
    if err.status_code == 422 and isinstance(err.details, dict):
        # Unreadable back barcode short-circuits with full 4-credit refund
        print("Retake:", err.details.get("failed_side"), err.details.get("capture_issue"))
    else:
        raise
```

### Extract tables from a multi-page PDF or photo

```python
from structocr import StructOCR

client = StructOCR()

pdf_res = client.extract_pdf("./statement.pdf", mode="tables", pages="1-5")
for table in pdf_res["document"]["tables"]:
    print(table["headers"], len(table["rows"]))

img_res = client.image_to_excel("./price-sheet.jpg")
print(img_res["document"]["tables"][0]["rows"])
```

### Scan a passport (or pass in-memory bytes)

```python
from structocr import StructOCR

client = StructOCR()
result = client.scan_passport("./passport.jpg")

if result.get("success"):
    data = result["data"]
    print(data.get("passport_number"))
    print(data.get("given_names"), data.get("surname"))
```

FastAPI and other server frameworks can pass uploaded bytes without a temporary file:

```python
content = await upload.read()
result = client.scan_passport(content)
```

## Methods

```text
verify_driver_license(front, back, *, min_age=None)
extract_pdf(file, *, mode="auto", pages=None, schema=None, stitch_tables=None)
image_to_excel(file, *, mode="tables", pages=None, schema=None, stitch_tables=None)
scan_passport(file)
scan_national_id(file)
scan_driver_license(file)
scan_driver_license_pdf417(file)
scan_health_card(file)
scan_proof_of_address(file)
scan_visa(file)
scan_vin(file)
scan_vin_pro(file)
scan_license_plate(file)
scan_vehicle_registration(file)
scan_auto_insurance(file)
scan_invoice(file)
scan_receipt(file, response_version=None, accuracy="standard")
scan_container(file)
scan_bill_of_lading(file)
scan_weighbridge_ticket(file)
scan_atm_cassette(file)
scan_hin(file)
get_account_balance()
```

- Single-document `scan_*` methods accept a local path or bytes up to 4.5 MB (JPG, PNG, WebP, HEIC, and PDF; `scan_driver_license_pdf417` and `verify_driver_license` accept JPG, PNG, WebP, and HEIC).
- `extract_pdf` and `image_to_excel` send `multipart/form-data` up to 10 MB (PDF, JPG, PNG, and WebP).

## Machine-Readable Specs & Automation

- **OpenAPI 3.1 Spec**: [`https://structocr.com/openapi.json`](https://structocr.com/openapi.json)
- **LLM Documentation Index**: [`https://structocr.com/llms.txt`](https://structocr.com/llms.txt) · [`https://structocr.com/llms-full.txt`](https://structocr.com/llms-full.txt)
- **n8n Workflow Guides**: [Driver License Verification](https://structocr.com/blog/platforms/n8n-driver-license-verification) · [Image to Excel](https://structocr.com/blog/platforms/n8n-image-to-excel-ocr) · [Saudi Istimara](https://structocr.com/blog/platforms/n8n-saudi-istimara-ocr)
- **API Reference**: [`https://structocr.com/developers`](https://structocr.com/developers?utm_source=pypi&utm_medium=readme&utm_campaign=sdk)

## Configuration

```python
client = StructOCR(
    api_key="YOUR_API_KEY",
    base_url="https://api.structocr.com/v1",
    timeout=60,
)
```

## Errors

API and network failures raise `StructOCRError`. Existing `except RuntimeError` code continues to work because `StructOCRError` extends `RuntimeError`.

```python
from structocr import StructOCRError

try:
    client.scan_passport("./passport.jpg")
except StructOCRError as error:
    print(error.status_code, error.code, error.retryable)
```

`retryable` is advisory only. The SDK does not automatically retry OCR requests because doing so without an idempotency key could charge a request twice.

## License

MIT
