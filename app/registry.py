from urllib.parse import quote

import requests
from flask import current_app


class RegistryError(Exception):
    pass


class RegistryUnavailable(RegistryError):
    pass


class RegistryNotFound(RegistryError):
    pass


class RegistryInvalidResponse(RegistryError):
    pass


class RegistryWriteUncertain(RegistryError):
    pass


class RegistryClient:

    def __init__(self):
        self.base_url = current_app.config[
            "REGISTRY_BASE_URL"
        ]
        self.timeout = current_app.config[
            "REGISTRY_TIMEOUT"
        ]

    @staticmethod
    def validate_response(response):
        try:
            record = response.json()
        except ValueError as exc:
            raise RegistryInvalidResponse(
                "Registry returned invalid JSON"
            ) from exc

        if not isinstance(record, dict):
            raise RegistryInvalidResponse(
                "Registry response must be an object"
            )

        required = (
            "id",
            "data",
            "receipt",
            "checksum",
            "version",
        )

        for field in required:
            if field not in record:
                raise RegistryInvalidResponse(
                    f"Missing Registry field: {field}"
                )

        if not isinstance(record["data"], dict):
            raise RegistryInvalidResponse(
                "Invalid Registry data"
            )

        for field in ("id", "receipt", "checksum"):
            value = record[field]
            if not isinstance(value, str) or not value:
                raise RegistryInvalidResponse(
                    f"Invalid Registry field: {field}"
                )

        if type(record["version"]) is not int:
            raise RegistryInvalidResponse(
                "Invalid Registry version"
            )

        return record

    def register(self, payload):
        url = f"{self.base_url}/api/v1/TAR"

        try:
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout,
                allow_redirects=False,
            )
        except requests.RequestException as exc:
            raise RegistryWriteUncertain(
                "Registry write outcome is unknown"
            ) from exc

        if response.status_code != 201:
            raise RegistryWriteUncertain(
                "Unexpected registration status: "
                f"{response.status_code}"
            )

        try:
            record = self.validate_response(response)
        except RegistryInvalidResponse as exc:
            raise RegistryWriteUncertain(
                "Registration response could not "
                "be validated"
            ) from exc

        if record["data"] != payload:
            raise RegistryWriteUncertain(
                "Returned metadata differs from "
                "submitted metadata"
            )

        return record

    def get(self, tar_id):
        encoded_id = quote(tar_id, safe=":")
        url = (
            f"{self.base_url}/api/v1/TAR/"
            f"{encoded_id}"
        )

        try:
            response = requests.get(
                url,
                timeout=self.timeout,
                allow_redirects=False,
            )
        except requests.RequestException as exc:
            raise RegistryUnavailable(
                "Registry could not be reached"
            ) from exc

        if response.status_code == 404:
            raise RegistryNotFound(
                "Registry record not found"
            )

        if response.status_code != 200:
            raise RegistryUnavailable(
                "Registry returned HTTP "
                f"{response.status_code}"
            )

        record = self.validate_response(response)

        if record["id"] != tar_id:
            raise RegistryInvalidResponse(
                "Registry returned a different TAR ID"
            )

        return record
