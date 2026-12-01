import base64
import json
import os
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union

import requests

from .version import __version__


FileInput = Union[str, os.PathLike, bytes, bytearray, memoryview]
MAX_FILE_SIZE = int(4.5 * 1024 * 1024)
MAX_PDF_EXTRACT_FILE_SIZE = 10 * 1024 * 1024
SUPPORTED_FORMATS = "JPG, PNG, WebP, HEIC, and PDF"
IMAGE_ONLY_FORMATS = "JPG, PNG, WebP, and HEIC"
PDF_EXTRACT_FORMATS = "PDF, JPG, PNG, and WebP"
RETRYABLE_STATUS_CODES = {429, 502, 503, 504}
HEIC_BRANDS = {"heic", "heix", "heim", "heis", "hevc", "hevx", "hevm", "hevs"}
HEIF_BRANDS = {"mif1", "msf1"}
PDF_EXTRACT_MODES = {"auto", "tables", "json"}

_MIME_TO_EXT = {
    "application/pdf": ".pdf",
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/heic": ".heic",
    "image/heif": ".heif",
}


class StructOCRError(RuntimeError):
    """Structured SDK error for API, network, and client failures."""

    def __init__(
        self,
        message: str,
        *,
        status_code: Optional[int] = None,
        code: Optional[str] = None,
        details: Any = None,
        retryable: bool = False,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.details = details
        self.retryable = retryable


class StructOCR:
    """Official Python client for the StructOCR REST API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.structocr.com/v1",
        timeout: float = 30.0,
    ) -> None:
        self.api_key = api_key or os.environ.get("STRUCTOCR_API_KEY")
        if not self.api_key:
            raise ValueError("API Key is required. Get one at https://structocr.com")

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "User-Agent": f"StructOCR-Python/{__version__}",
        })

    @staticmethod
    def _detect_heif(content: bytes) -> Optional[str]:
        if len(content) < 12 or content[4:8] != b"ftyp":
            return None
        box_size = min(int.from_bytes(content[0:4], "big"), len(content))
        brands = [content[8:12].decode("latin1")]
        for offset in range(16, box_size - 3, 4):
            brands.append(content[offset : offset + 4].decode("latin1"))
        if any(brand in ("avif", "avis") for brand in brands):
            return None
        if any(brand in HEIC_BRANDS for brand in brands):
            return "image/heic"
        if any(brand in HEIF_BRANDS for brand in brands):
            return "image/heif"
        return None

    @staticmethod
    def _detect_mime(content: bytes) -> Optional[str]:
        if content.startswith(b"%PDF"):
            return "application/pdf"
        if content.startswith(b"\xff\xd8\xff"):
            return "image/jpeg"
        if content.startswith(b"\x89PNG\r\n\x1a\n"):
            return "image/png"
        if len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP":
            return "image/webp"
        return StructOCR._detect_heif(content)

    @staticmethod
    def _read_file_with_meta(
        file: FileInput,
        *,
        allow_pdf: bool = True,
        allow_heic: bool = True,
        max_size: int = MAX_FILE_SIZE,
    ) -> Tuple[bytes, str, str]:
        filename: Optional[str] = None
        if isinstance(file, (bytes, bytearray, memoryview)):
            content = bytes(file)
        else:
            path = Path(file)
            if not path.is_file():
                raise FileNotFoundError(f"File not found: {path}")
            content = path.read_bytes()
            filename = path.name

        if not content:
            raise ValueError("File is empty")
        if len(content) > max_size:
            limit_label = "10MB" if max_size == MAX_PDF_EXTRACT_FILE_SIZE else "4.5MB"
            raise ValueError(f"File exceeds the maximum allowed size of {limit_label}")

        mime_type = StructOCR._detect_mime(content)
        if mime_type is None:
            formats = SUPPORTED_FORMATS if (allow_pdf and allow_heic) else (
                PDF_EXTRACT_FORMATS if allow_pdf else IMAGE_ONLY_FORMATS
            )
            raise ValueError(f"Unsupported file format. Supported formats: {formats}")
        if not allow_pdf and mime_type == "application/pdf":
            raise ValueError(f"Unsupported file format. Supported formats: {IMAGE_ONLY_FORMATS}")
        if not allow_heic and mime_type in ("image/heic", "image/heif"):
            formats = PDF_EXTRACT_FORMATS if allow_pdf else "JPG, PNG, and WebP"
            raise ValueError(f"Unsupported file format. Supported formats: {formats}")

        resolved_name = filename or f"upload{_MIME_TO_EXT.get(mime_type, '.bin')}"
        return content, mime_type, resolved_name

    @staticmethod
    def _read_file(
        file: FileInput,
        *,
        allow_pdf: bool = True,
        allow_heic: bool = True,
        max_size: int = MAX_FILE_SIZE,
    ) -> bytes:
        content, _, _ = StructOCR._read_file_with_meta(
            file,
            allow_pdf=allow_pdf,
            allow_heic=allow_heic,
            max_size=max_size,
        )
        return content

    @staticmethod
    def _response_data(response: requests.Response) -> Dict[str, Any]:
        try:
            data = response.json()
        except ValueError as error:
            raise StructOCRError(
                "StructOCR API returned an invalid JSON response",
                status_code=getattr(response, "status_code", None),
                code="INVALID_RESPONSE",
            ) from error
        if not isinstance(data, dict):
            raise StructOCRError(
                "StructOCR API returned an invalid response object",
                status_code=getattr(response, "status_code", None),
                code="INVALID_RESPONSE",
                details=data,
            )
        return data

    @staticmethod
    def _raise_api_error(response: requests.Response, error: Exception) -> None:
        try:
            details = response.json()
        except ValueError:
            details = None
        status = getattr(response, "status_code", None)
        status = status if isinstance(status, int) else None
        code = None
        message = None
        if isinstance(details, dict):
            code = details.get("code") or details.get("error")
            message = details.get("message")
        if not message:
            message = f"StructOCR API request failed with HTTP {status or 'unknown'}"
        raise StructOCRError(
            message,
            status_code=status,
            code=code,
            details=details,
            retryable=status in RETRYABLE_STATUS_CODES,
        ) from error

    def _post_json(
        self,
        endpoint: str,
        payload: Dict[str, Any],
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        try:
            request_kwargs: Dict[str, Any] = {"json": payload, "timeout": self.timeout}
            if params is not None:
                request_kwargs["params"] = params
            response = self.session.post(f"{self.base_url}/{endpoint}", **request_kwargs)
        except requests.exceptions.RequestException as error:
            raise StructOCRError(
                f"Network error while calling StructOCR API: {error}",
                code="NETWORK_ERROR",
                retryable=True,
            ) from error
        try:
            response.raise_for_status()
        except requests.exceptions.RequestException as error:
            self._raise_api_error(response, error)
        return self._response_data(response)

    def _post_image(
        self,
        endpoint: str,
        file: FileInput,
        params: Optional[Dict[str, Any]] = None,
        *,
        allow_pdf: bool = True,
    ) -> Dict[str, Any]:
        """Read a local file or bytes and send it as Base64 JSON in ``img``."""
        content = self._read_file(file, allow_pdf=allow_pdf)
        payload = {"img": base64.b64encode(content).decode("ascii")}
        return self._post_json(endpoint, payload, params=params)

    def _post_multipart_extract(
        self,
        endpoint: str,
        file: FileInput,
        *,
        mode: str,
        pages: Optional[str] = None,
        schema: Optional[Union[str, Dict[str, Any]]] = None,
        stitch_tables: Optional[bool] = None,
    ) -> Dict[str, Any]:
        if mode not in PDF_EXTRACT_MODES:
            raise StructOCRError(
                'mode must be "auto", "tables", or "json"',
                code="INVALID_OPTIONS",
            )
        content, mime_type, filename = self._read_file_with_meta(
            file,
            allow_pdf=True,
            allow_heic=False,
            max_size=MAX_PDF_EXTRACT_FILE_SIZE,
        )

        form_data: Dict[str, str] = {"mode": mode}
        if pages is not None and str(pages).strip():
            form_data["pages"] = str(pages).strip()
        if schema is not None:
            if isinstance(schema, dict):
                form_data["schema"] = json.dumps(schema)
            elif isinstance(schema, str):
                if schema.strip():
                    form_data["schema"] = schema.strip()
            else:
                raise StructOCRError(
                    "schema must be a string or dict",
                    code="INVALID_OPTIONS",
                )
        if stitch_tables is not None:
            if not isinstance(stitch_tables, bool):
                raise StructOCRError(
                    "stitch_tables must be a boolean",
                    code="INVALID_OPTIONS",
                )
            form_data["stitch_tables"] = "true" if stitch_tables else "false"

        try:
            response = self.session.post(
                f"{self.base_url}/{endpoint}",
                files={"file": (filename, content, mime_type)},
                data=form_data,
                headers={"Content-Type": None},
                timeout=self.timeout,
            )
        except requests.exceptions.RequestException as error:
            raise StructOCRError(
                f"Network error while calling StructOCR API: {error}",
                code="NETWORK_ERROR",
                retryable=True,
            ) from error
        try:
            response.raise_for_status()
        except requests.exceptions.RequestException as error:
            self._raise_api_error(response, error)
        return self._response_data(response)

    def get_account_balance(self) -> Dict[str, Any]:
        """Return account-level and current-key usage from ``/account/balance``."""
        try:
            response = self.session.get(
                f"{self.base_url}/account/balance",
                timeout=self.timeout,
            )
        except requests.exceptions.RequestException as error:
            raise StructOCRError(
                f"Network error while calling StructOCR API: {error}",
                code="NETWORK_ERROR",
                retryable=True,
            ) from error
        try:
            response.raise_for_status()
        except requests.exceptions.RequestException as error:
            self._raise_api_error(response, error)
        return self._response_data(response)

    def scan_passport(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("passport", file)

    def scan_national_id(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("national-id", file)

    def scan_driver_license(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("driver-license", file)

    def scan_driver_license_pdf417(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("driver-license-pdf417", file, allow_pdf=False)

    def verify_driver_license(
        self,
        front: FileInput,
        back: FileInput,
        *,
        min_age: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Verify US/Canadian driver license front + back PDF417 in one zero-retention call.

        Accepts JPG, PNG, WebP, or native iPhone HEIC/HEIF up to 4.5MB per image.
        Costs 4 credits per completed verification; unreadable back barcodes (HTTP 422)
        short-circuit and automatically refund all 4 credits.
        """
        if min_age is not None:
            if isinstance(min_age, bool) or not isinstance(min_age, int) or min_age < 1 or min_age > 120:
                raise StructOCRError(
                    "min_age must be an integer between 1 and 120",
                    code="INVALID_OPTIONS",
                )

        front_bytes = self._read_file(front, allow_pdf=False)
        back_bytes = self._read_file(back, allow_pdf=False)
        payload: Dict[str, Any] = {
            "front": base64.b64encode(front_bytes).decode("ascii"),
            "back": base64.b64encode(back_bytes).decode("ascii"),
        }
        if min_age is not None:
            payload["min_age"] = min_age
        return self._post_json("driver-license-verify", payload)

    def extract_pdf(
        self,
        file: FileInput,
        *,
        mode: str = "auto",
        pages: Optional[str] = None,
        schema: Optional[Union[str, Dict[str, Any]]] = None,
        stitch_tables: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Extract structured tables, key-value fields, or custom schema JSON from PDFs or images.

        Uses multipart/form-data (up to 10MB; PDF, JPG, PNG, WebP) with strict zero data retention.
        Costs 2 credits per succeeded page (up to 20 pages); failed pages refund automatically.
        """
        return self._post_multipart_extract(
            "pdf-extract",
            file,
            mode=mode,
            pages=pages,
            schema=schema,
            stitch_tables=stitch_tables,
        )

    def image_to_excel(
        self,
        file: FileInput,
        *,
        mode: str = "tables",
        pages: Optional[str] = None,
        schema: Optional[Union[str, Dict[str, Any]]] = None,
        stitch_tables: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Extract clean spreadsheet-ready headers and rows from table photos or PDFs.

        Uses multipart/form-data (up to 10MB; JPG, PNG, WebP, or PDF) with strict zero data retention.
        Defaults to ``mode="tables"``. Costs 2 credits per succeeded image/page.
        """
        return self._post_multipart_extract(
            "image-to-excel",
            file,
            mode=mode,
            pages=pages,
            schema=schema,
            stitch_tables=stitch_tables,
        )

    def scan_health_card(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("health-card", file)

    def scan_proof_of_address(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("proof-of-address", file)

    def scan_visa(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("visa", file)

    def scan_invoice(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("invoice", file)

    def scan_vin(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("vin", file)

    def scan_vin_pro(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("vin-pro", file)

    def scan_container(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("container", file)

    def scan_bill_of_lading(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("bill-of-lading", file)

    def scan_hin(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("hin", file)

    def scan_receipt(
        self,
        file: FileInput,
        response_version: Optional[int] = None,
        accuracy: str = "standard",
    ) -> Dict[str, Any]:
        if response_version not in (None, 2):
            raise StructOCRError(
                "response_version must be 2 when provided; Receipt v1 is retired",
                code="INVALID_OPTIONS",
            )
        if accuracy not in ("standard", "enhanced"):
            raise StructOCRError(
                'accuracy must be "standard" or "enhanced"',
                code="INVALID_OPTIONS",
            )
        if accuracy == "standard" and response_version is None:
            return self._post_image("receipt", file)
        params: Dict[str, Any] = {}
        if response_version == 2:
            params["response_version"] = 2
        if accuracy == "enhanced":
            params["accuracy"] = "enhanced"
        return self._post_image(
            "receipt",
            file,
            params=params,
        )

    def scan_license_plate(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("license-plate", file)

    def scan_vehicle_registration(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("vehicle-registration", file)

    def scan_auto_insurance(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("auto-insurance", file)

    def scan_atm_cassette(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("atm-cassette", file)

    def scan_weighbridge_ticket(self, file: FileInput) -> Dict[str, Any]:
        return self._post_image("weighbridge-ticket", file)
