from __future__ import annotations

from collections.abc import Collection
from typing import Optional

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient


class Client:
    def __init__(
        self,
        auth_source: IAuthorizationSource | str,
        data_source: Optional[IAccountDataSource],
    ) -> None:
        if isinstance(auth_source, str):
            if data_source is not None:
                raise OperationException(
                    OperationResponse(OperationResponse.NULL_ARGUMENT)
                )
            api_client = ApiClient(auth_source)
            self.account_manager = AccountManager(api_client, api_client)
            return
        self.account_manager = AccountManager(auth_source, data_source)

    def get_account_manager(self) -> AccountManager:
        return self.account_manager

    @staticmethod
    def _raise_first_known(
        exceptions: Collection[OperationException], known_codes: Collection[int]
    ) -> None:
        for error in exceptions:
            if error.response.code in known_codes:
                raise error
            print(error)

    def register(self, login: str, password: str) -> Optional[Account]:
        previous_count = len(self.account_manager.get_exceptions())
        account = self.account_manager.register(login, password)
        if account is None:
            errors = list(self.account_manager.get_exceptions())[previous_count:]
            self._raise_first_known(
                errors,
                known_codes={
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.ALREADY_INITIATED,
                    OperationResponse.ALREADY_LOGGED,
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.CONNECTION_ERROR,
                },
            )
        return account

    def login(self, login: str, password: str) -> Optional[Account]:
        previous_count = len(self.account_manager.get_exceptions())
        account = self.account_manager.login(login, password)
        if account is None:
            errors = list(self.account_manager.get_exceptions())[previous_count:]
            self._raise_first_known(
                errors,
                known_codes={
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.CONNECTION_ERROR,
                    OperationResponse.ALREADY_LOGGED,
                    OperationResponse.NO_USER_INCORRECT_PASSWORD,
                },
            )
        return account

    def logout(self, account: Optional[Account]) -> bool:
        previous_count = len(self.account_manager.get_exceptions())
        result = self.account_manager.logout(account)
        if not result:
            errors = list(self.account_manager.get_exceptions())[previous_count:]
            self._raise_first_known(
                errors,
                known_codes={
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.NOT_LOGGED,
                    OperationResponse.INCORRECT_SESSION,
                    OperationResponse.CONNECTION_ERROR,
                },
            )
        return result

    @staticmethod
    def _numeric_result(response: OperationResponse) -> float:
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return response.body
        if response.code == OperationResponse.INCORRECT_RESPONSE:
            print(response)
            return float("nan")
        raise OperationException(response)

    @staticmethod
    def get_balance(account: Account) -> float:
        return Client._numeric_result(account.get_balance())

    @staticmethod
    def withdraw(account: Account, amount: float) -> float:
        return Client._numeric_result(account.withdraw(amount))

    @staticmethod
    def deposit(account: Account, amount: float) -> float:
        return Client._numeric_result(account.deposit(amount))
