import base64
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import requests

from structocr import StructOCR, StructOCRError, __version__
from structocr.client import MAX_FILE_SIZE, MAX_PDF_EXTRACT_FILE_SIZE


JPEG = b"\xff\xd8\xff\xe0test"
PNG = b"\x89PNG\r\n\x1a\ntest"
PDF = b"%PDF-1.7\ntest"
HEIC = b"\x00\x00\x00\x18ftypheic\x00\x00\x00\x00mif1heic"
HEIF = b"\x00\x00\x00\x14ftypmif1\x00\x00\x00\x00mif1"
AVIF = b"\x00\x00\x00\x18ftypavif\x00\x00\x00\x00mif1avif"


class StructOCRTests(unittest.TestCase):
    def setUp(self):
        self.client = StructOCR("test-key", base_url="https://example.test/v1")

    def test_user_agent_uses_package_version(self):
        self.assertEqual(
            self.client.session.headers["User-Agent"],
            f"StructOCR-Python/{__version__}",
        )

    def test_path_is_sent_as_base64_json(self):
        response = Mock()
        response.json.return_value = {"success": True}
        response.raise_for_status.return_value = None
        self.client.session.post = Mock(return_value=response)

        with tempfile.NamedTemporaryFile(suffix=".jpg") as image:
            image.write(JPEG)
            image.flush()
            result = self.client.scan_passport(image.name)

        self.assertEqual(result, {"success": True})
        self.client.session.post.assert_called_once_with(
            "https://example.test/v1/passport",
            json={"img": base64.b64encode(JPEG).decode("ascii")},
            timeout=30.0,
        )

    def test_bytes_and_pdf_are_supported(self):
        response = Mock()
        response.json.return_value = {"success": True}
        response.raise_for_status.return_value = None
        self.client.session.post = Mock(return_value=response)

        self.client.scan_invoice(PDF)

        payload = self.client.session.post.call_args.kwargs["json"]
        self.assertEqual(base64.b64decode(payload["img"]), PDF)

    def test_heic_and_heif_are_supported_and_avif_is_rejected(self):
        self.assertEqual(StructOCR._detect_mime(HEIC), "image/heic")
        self.assertEqual(StructOCR._detect_mime(HEIF), "image/heif")
        self.assertIsNone(StructOCR._detect_mime(AVIF))

        response = Mock()
        response.json.return_value = {"success": True}
        response.raise_for_status.return_value = None
        self.client.session.post = Mock(return_value=response)

        self.client.scan_driver_license_pdf417(HEIC)
        payload = self.client.session.post.call_args.kwargs["json"]
        self.assertEqual(base64.b64decode(payload["img"]), HEIC)

        with self.assertRaisesRegex(ValueError, "Unsupported file format"):
            self.client.scan_driver_license_pdf417(AVIF)

    def test_rejects_unknown_format(self):
        with self.assertRaisesRegex(ValueError, "Unsupported file format"):
            self.client.scan_passport(b"plain text")

    def test_rejects_decoded_file_over_limit(self):
        oversized = JPEG + b"0" * MAX_FILE_SIZE
        with self.assertRaisesRegex(ValueError, "4.5MB"):
            self.client.scan_passport(oversized)

    def test_new_endpoint_methods(self):
        self.client._post_image = Mock(return_value={"success": True})
        self.client.scan_vehicle_registration(JPEG)
        self.client.scan_atm_cassette(JPEG)
        self.client.scan_weighbridge_ticket(JPEG)
        self.client.scan_driver_license_pdf417(JPEG)
        self.client.scan_health_card(PDF)
        self.client.scan_proof_of_address(PDF)
        self.client.scan_visa(PDF)
        self.client.scan_vin_pro(JPEG)
        self.client.scan_auto_insurance(PDF)
        self.client.scan_bill_of_lading(PDF)
        self.assertEqual(
            [call.args[0] for call in self.client._post_image.call_args_list],
            [
                "vehicle-registration",
                "atm-cassette",
                "weighbridge-ticket",
                "driver-license-pdf417",
                "health-card",
                "proof-of-address",
                "visa",
                "vin-pro",
                "auto-insurance",
                "bill-of-lading",
            ],
        )
        self.assertFalse(self.client._post_image.call_args_list[3].kwargs["allow_pdf"])

    def test_verify_driver_license_sends_front_back_and_optional_min_age(self):
        response = Mock()
        response.json.return_value = {
            "success": True,
            "data": {"verification": {"overall_status": "verified_match"}},
        }
        response.raise_for_status.return_value = None
        self.client.session.post = Mock(return_value=response)

        result = self.client.verify_driver_license(JPEG, HEIC, min_age=21)

        self.assertTrue(result["success"])
        self.client.session.post.assert_called_once_with(
            "https://example.test/v1/driver-license-verify",
            json={
                "front": base64.b64encode(JPEG).decode("ascii"),
                "back": base64.b64encode(HEIC).decode("ascii"),
                "min_age": 21,
            },
            timeout=30.0,
        )

    def test_verify_driver_license_omits_min_age_when_unset_and_validates_inputs(self):
        response = Mock()
        response.json.return_value = {"success": True}
        response.raise_for_status.return_value = None
        self.client.session.post = Mock(return_value=response)

        self.client.verify_driver_license(JPEG, PNG)
        payload = self.client.session.post.call_args.kwargs["json"]
        self.assertNotIn("min_age", payload)

        self.client.session.post.reset_mock()
        for bad_age in (0, 121, True, "21"):
            with self.assertRaises(StructOCRError) as caught:
                self.client.verify_driver_license(JPEG, PNG, min_age=bad_age)  # type: ignore[arg-type]
            self.assertEqual(caught.exception.code, "INVALID_OPTIONS")
        with self.assertRaisesRegex(ValueError, "JPG, PNG, WebP, and HEIC"):
            self.client.verify_driver_license(PDF, JPEG)
        with self.assertRaisesRegex(ValueError, "JPG, PNG, WebP, and HEIC"):
            self.client.verify_driver_license(JPEG, PDF)
        self.client.session.post.assert_not_called()

    def test_verify_driver_license_surfaces_422_capture_details(self):
        response = Mock(status_code=422)
        response.json.return_value = {
            "success": False,
            "error": "PDF417_NOT_DECODED",
            "message": "Barcode out of focus.",
            "failed_side": "back",
            "capture_issue": "out_of_focus",
        }
        response.raise_for_status.side_effect = requests.exceptions.HTTPError("422")
        self.client.session.post = Mock(return_value=response)

        with self.assertRaises(StructOCRError) as caught:
            self.client.verify_driver_license(JPEG, HEIC)

        self.assertEqual(caught.exception.status_code, 422)
        self.assertEqual(caught.exception.code, "PDF417_NOT_DECODED")
        self.assertFalse(caught.exception.retryable)
        self.assertEqual(caught.exception.details["failed_side"], "back")
        self.assertEqual(caught.exception.details["capture_issue"], "out_of_focus")

    def test_extract_pdf_and_image_to_excel_use_multipart_with_options(self):
        response = Mock()
        response.json.return_value = {"success": True, "document": {"tables": []}}
        response.raise_for_status.return_value = None
        self.client.session.post = Mock(return_value=response)

        self.client.extract_pdf(
            PDF,
            mode="json",
            pages="1-3",
            schema={"invoice_number": "string"},
            stitch_tables=False,
        )
        call_args = self.client.session.post.call_args
        self.assertEqual(call_args.args[0], "https://example.test/v1/pdf-extract")
        self.assertEqual(call_args.kwargs["headers"], {"Content-Type": None})
        self.assertEqual(call_args.kwargs["files"]["file"], ("upload.pdf", PDF, "application/pdf"))
        self.assertEqual(call_args.kwargs["data"]["mode"], "json")
        self.assertEqual(call_args.kwargs["data"]["pages"], "1-3")
        self.assertEqual(json.loads(call_args.kwargs["data"]["schema"]), {"invoice_number": "string"})
        self.assertEqual(call_args.kwargs["data"]["stitch_tables"], "false")

        self.client.session.post.reset_mock()
        self.client.image_to_excel(JPEG)
        img_call = self.client.session.post.call_args
        self.assertEqual(img_call.args[0], "https://example.test/v1/image-to-excel")
        self.assertEqual(img_call.kwargs["data"], {"mode": "tables"})
        self.assertEqual(img_call.kwargs["files"]["file"], ("upload.jpg", JPEG, "image/jpeg"))

    def test_extract_pdf_validates_mode_format_and_10mb_limit(self):
        self.client.session.post = Mock()
        with self.assertRaises(StructOCRError) as caught:
            self.client.extract_pdf(PDF, mode="markdown")
        self.assertEqual(caught.exception.code, "INVALID_OPTIONS")

        with self.assertRaisesRegex(ValueError, "PDF, JPG, PNG, and WebP"):
            self.client.extract_pdf(HEIC)

        oversized = PDF + b"0" * MAX_PDF_EXTRACT_FILE_SIZE
        with self.assertRaisesRegex(ValueError, "10MB"):
            self.client.extract_pdf(oversized)
        self.client.session.post.assert_not_called()

    def test_new_document_endpoints_accept_pdf_bytes(self):
        response = Mock()
        response.json.return_value = {"success": True}
        response.raise_for_status.return_value = None
        self.client.session.post = Mock(return_value=response)

        self.client.scan_proof_of_address(PDF)
        self.client.scan_visa(PDF)
        self.client.scan_bill_of_lading(PDF)
        self.client.scan_health_card(PDF)
        self.client.scan_auto_insurance(PDF)

        called_urls = [call.args[0] for call in self.client.session.post.call_args_list]
        self.assertEqual(
            called_urls,
            [
                "https://example.test/v1/proof-of-address",
                "https://example.test/v1/visa",
                "https://example.test/v1/bill-of-lading",
                "https://example.test/v1/health-card",
                "https://example.test/v1/auto-insurance",
            ],
        )
        for call in self.client.session.post.call_args_list:
            self.assertEqual(base64.b64decode(call.kwargs["json"]["img"]), PDF)

    def test_receipt_uses_v2_default_and_only_sends_enhanced_accuracy(self):
        self.client._post_image = Mock(return_value={"success": True})
        self.client.scan_receipt(JPEG)
        self.client.scan_receipt(JPEG, accuracy="enhanced")
        self.client.scan_receipt(JPEG, response_version=2)

        self.assertEqual(self.client._post_image.call_args_list[0].args, ("receipt", JPEG))
        self.assertEqual(
            self.client._post_image.call_args_list[1].kwargs["params"],
            {"accuracy": "enhanced"},
        )
        self.assertEqual(
            self.client._post_image.call_args_list[2].kwargs["params"],
            {"response_version": 2},
        )

    def test_invalid_receipt_options_fail_before_request(self):
        self.client._post_image = Mock(return_value={"success": True})
        with self.assertRaises(StructOCRError) as caught:
            self.client.scan_receipt(JPEG, response_version=1)
        self.assertEqual(caught.exception.code, "INVALID_OPTIONS")
        self.client._post_image.assert_not_called()

    def test_pdf417_rejects_pdf_before_request(self):
        self.client.session.post = Mock()
        with self.assertRaisesRegex(ValueError, "JPG, PNG, WebP, and HEIC"):
            self.client.scan_driver_license_pdf417(PDF)
        self.client.session.post.assert_not_called()

    def test_structured_api_error(self):
        response = Mock(status_code=503)
        response.json.return_value = {
            "success": False,
            "code": "SYSTEM_BUSY",
            "message": "Please try again later.",
        }
        response.raise_for_status.side_effect = requests.exceptions.HTTPError("503")
        self.client.session.post = Mock(return_value=response)

        with self.assertRaises(StructOCRError) as caught:
            self.client.scan_passport(JPEG)

        self.assertEqual(caught.exception.status_code, 503)
        self.assertEqual(caught.exception.code, "SYSTEM_BUSY")
        self.assertTrue(caught.exception.retryable)
        self.assertEqual(caught.exception.details["success"], False)

    def test_balance_uses_get_without_body(self):
        response = Mock()
        response.json.return_value = {"account": {"credits_remaining": 200}}
        response.raise_for_status.return_value = None
        self.client.session.get = Mock(return_value=response)

        result = self.client.get_account_balance()

        self.assertEqual(result["account"]["credits_remaining"], 200)
        self.client.session.get.assert_called_once_with(
            "https://example.test/v1/account/balance",
            timeout=30.0,
        )

    def test_reads_canonical_environment_variable(self):
        with patch.dict(os.environ, {"STRUCTOCR_API_KEY": "env-key"}):
            client = StructOCR()
        self.assertEqual(client.api_key, "env-key")


if __name__ == "__main__":
    unittest.main()
