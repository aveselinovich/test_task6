from __future__ import annotations

import base64
import json
from io import BytesIO
from typing import Any, ClassVar

from javaobj import load


class OperationResponse:
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    ACCOUNT_MANAGER_RESPONSE: ClassVar[OperationResponse]
    NO_USER_INCORRECT_PASSWORD_RESPONSE: ClassVar[OperationResponse]
    UNDEFINED_ERROR_RESPONSE: ClassVar[OperationResponse]
    NOT_LOGGED_RESPONSE: ClassVar[OperationResponse]
    INCORRECT_SESSION_RESPONSE: ClassVar[OperationResponse]
    SUCCEED_RESPONSE: ClassVar[OperationResponse]
    NO_MONEY_RESPONSE: ClassVar[OperationResponse]
    ENCODING_ERROR_RESPONSE: ClassVar[OperationResponse]
    ALREADY_INITIATED_RESPONSE: ClassVar[OperationResponse]
    NULL_ARGUMENT_EXCEPTION: ClassVar[OperationResponse]
    CONNECTION_ERROR_RESPONSE: ClassVar[OperationResponse]

    def __init__(self, code: int, body: Any = None) -> None:
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        result = str(self.code)
        if self.body is None:
            return result
        if isinstance(self.body, OperationResponse):
            return result + "|3|" + self.body.to_result_string()
        if isinstance(self.body, str):
            return result + "|1|" + self.body
        return result + "|2|" + self._response_to_string(self.body)

    @classmethod
    def from_string(cls, value: str) -> OperationResponse:
        parts = value.split("|", 2)
        try:
            code = int(parts[0])
            if len(parts) == 1:
                return OperationResponse(code)
            if len(parts) != 3:
                raise ValueError("Malformed operation response")

            mode = int(parts[1])
            payload = parts[2]
            if mode == 1:
                return OperationResponse(code, payload)
            if mode == 2:
                return OperationResponse(code, cls._response_from_string(payload))
            if mode == 3:
                return OperationResponse(code, cls.from_string(payload))
        except (TypeError, ValueError, RuntimeError):
            return OperationResponse(cls.UNDEFINED_ERROR, value)

        return OperationResponse(cls.UNDEFINED_ERROR, value)

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONSE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEY ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        result = self.code_to_error_message(self.code)
        if self.body is not None:
            result += f"[{self.body}]"
        return result

    @staticmethod
    def _response_to_string(obj: Any) -> str:
        try:
            serialized = json.dumps(obj).encode("utf-8")
        except (TypeError, ValueError) as error:
            raise RuntimeError(f"Serialization error: {error}") from error
        return base64.b64encode(serialized).decode("ascii")

    @staticmethod
    def _response_from_string(value: str) -> Any:
        data = b""
        try:
            data = base64.b64decode(value, validate=True)
            java_obj = load(BytesIO(data))
            return getattr(java_obj, "value", java_obj)
        except Exception as java_error:
            try:
                return json.loads(data.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise RuntimeError("Deserialization error") from java_error


OperationResponse.ACCOUNT_MANAGER_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_LOGGED
)
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE = OperationResponse(
    OperationResponse.NO_USER_INCORRECT_PASSWORD
)
OperationResponse.UNDEFINED_ERROR_RESPONSE = OperationResponse(
    OperationResponse.UNDEFINED_ERROR
)
OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.SUCCEED_RESPONSE = OperationResponse(OperationResponse.SUCCEED)
OperationResponse.NO_MONEY_RESPONSE = OperationResponse(OperationResponse.NO_MONEY)
OperationResponse.ENCODING_ERROR_RESPONSE = OperationResponse(
    OperationResponse.ENCODING_ERROR
)
OperationResponse.ALREADY_INITIATED_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_INITIATED
)
OperationResponse.NULL_ARGUMENT_EXCEPTION = OperationResponse(
    OperationResponse.NULL_ARGUMENT
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
