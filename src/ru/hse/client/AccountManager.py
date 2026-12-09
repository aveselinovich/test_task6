from collections import deque
from collections.abc import Collection
from threading import Lock
from typing import Optional

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse


class AccountManager:
    def __init__(
        self,
        authorization_source: Optional[IAuthorizationSource],
        account_data_source: Optional[IAccountDataSource],
    ) -> None:
        self.server_auth_data: Optional[IAuthorizationSource] = None
        self.server_accounts_data: Optional[IAccountDataSource] = None
        self.exceptions_list: deque[OperationException] = deque()
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()
        self.active_accounts: dict[str, Account] = {}
        self.init(authorization_source, account_data_source)

    @staticmethod
    def get_encoded_password(password: str) -> Optional[str]:
        return f"encoded_{password}" if password else None

    def init(
        self,
        auth_source: Optional[IAuthorizationSource],
        data_source: Optional[IAccountDataSource],
    ) -> None:
        if self.server_auth_data is not None or self.server_accounts_data is not None:
            response = OperationResponse(OperationResponse.ALREADY_INITIATED)
            raise OperationException(response)
        if auth_source is None or data_source is None:
            response = OperationResponse(OperationResponse.NULL_ARGUMENT)
            raise OperationException(response)
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source

    def register(self, login: str, password: str) -> Optional[Account]:
        if not login or not password:
            self._record_code(OperationResponse.NULL_ARGUMENT)
            return None

        with self.accounts_lock:
            active_account = self.active_accounts.get(login)
            if active_account is not None:
                self._record_code(OperationResponse.ALREADY_INITIATED)
                return None

            encoded = self.get_encoded_password(password)
            if encoded is None:
                self._record_code(OperationResponse.ENCODING_ERROR)
                return None
            response = self.call_register(login, encoded)
            return self._finish_authentication(
                login,
                response,
                known_errors={
                    OperationResponse.CONNECTION_ERROR,
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.INCORRECT_RESPONSE,
                    OperationResponse.ALREADY_LOGGED,
                    OperationResponse.ALREADY_INITIATED,
                },
            )

    def login(self, login: str, password: str) -> Optional[Account]:
        if not login or not password:
            self._record_code(OperationResponse.NULL_ARGUMENT)
            return None

        with self.accounts_lock:
            active_account = self.active_accounts.get(login)
            if active_account is not None:
                response = OperationResponse(
                    OperationResponse.ALREADY_LOGGED,
                    active_account.active_session,
                )
                self.register_exception(OperationException(response))
                return None

            encoded = self.get_encoded_password(password)
            if encoded is None:
                self._record_code(OperationResponse.ENCODING_ERROR)
                return None
            response = self.call_login(login, encoded)
            return self._finish_authentication(
                login,
                response,
                known_errors={
                    OperationResponse.CONNECTION_ERROR,
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.NO_USER_INCORRECT_PASSWORD,
                    OperationResponse.INCORRECT_RESPONSE,
                    OperationResponse.ALREADY_LOGGED,
                },
            )

    def _finish_authentication(
        self,
        login: str,
        response: OperationResponse,
        known_errors: Collection[int],
    ) -> Optional[Account]:
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, Account
        ):
            self.active_accounts[login] = response.body
            return response.body
        if response.code in known_errors:
            self.register_exception(OperationException(response))
        else:
            invalid = OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
            self.register_exception(OperationException(invalid))
        return None

    def _build_account_response(
        self,
        login: str,
        response: OperationResponse,
        passthrough_codes: Collection[int],
    ) -> OperationResponse:
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, int
        ):
            account = Account(login)
            account.active_session = response.body
            if self.server_accounts_data is not None:
                account.init_data_storage(self.server_accounts_data)
            return OperationResponse(OperationResponse.SUCCEED, account)
        if response.code in passthrough_codes:
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def call_register(self, login: str, password: str) -> OperationResponse:
        if self.server_auth_data is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        response = self.server_auth_data.register(login, password)
        return self._build_account_response(
            login,
            response,
            passthrough_codes={
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.UNDEFINED_ERROR,
                OperationResponse.ALREADY_INITIATED,
                OperationResponse.ALREADY_LOGGED,
            },
        )

    def call_login(self, login: str, password: str) -> OperationResponse:
        if self.server_auth_data is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        response = self.server_auth_data.login(login, password)
        return self._build_account_response(
            login,
            response,
            passthrough_codes={
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.UNDEFINED_ERROR,
                OperationResponse.NO_USER_INCORRECT_PASSWORD,
                OperationResponse.ALREADY_LOGGED,
            },
        )

    def call_logout(self, account: Account) -> OperationResponse:
        if self.server_auth_data is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        session = account.get_active_session()
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.server_auth_data.logout(account.get_login(), session)
        if response.code in {
            OperationResponse.SUCCEED,
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.UNDEFINED_ERROR,
            OperationResponse.NOT_LOGGED,
            OperationResponse.INCORRECT_SESSION,
        }:
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def logout(self, account: Optional[Account]) -> bool:
        if account is None or not account.get_login():
            self._record_code(OperationResponse.NULL_ARGUMENT)
            return False

        with self.accounts_lock:
            active_account = self.active_accounts.get(account.get_login())
            if active_account is None:
                self._record_code(OperationResponse.NOT_LOGGED)
                return False

            response = self.call_logout(active_account)
            if response.code == OperationResponse.SUCCEED:
                del self.active_accounts[account.get_login()]
                return True
            known_errors = {
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.UNDEFINED_ERROR,
                OperationResponse.NOT_LOGGED,
                OperationResponse.INCORRECT_SESSION,
                OperationResponse.INCORRECT_RESPONSE,
            }
            if response.code in known_errors:
                self.register_exception(OperationException(response))
            else:
                invalid = OperationResponse(
                    OperationResponse.INCORRECT_RESPONSE, response
                )
                self.register_exception(OperationException(invalid))
            return False

    def _record_code(self, code: int) -> None:
        self.register_exception(OperationException(OperationResponse(code)))

    def register_exception(self, exception: OperationException) -> None:
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> Collection[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)
