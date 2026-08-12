import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from student_account import BankAccount


def test_account_creation_sets_owner_balance_and_transactions():
    account = BankAccount("Alice", 100)

    assert account.owner == "Alice"
    assert account.balance == 100.0
    assert account.transaction_count == 0


@pytest.mark.parametrize(
    "owner, opening_balance, message",
    [
        ("", 0, "Owner name cannot be empty."),
        ("   ", 0, "Owner name cannot be empty."),
        ("Alice", -1, "Opening balance cannot be negative."),
    ],
)
def test_account_creation_rejects_invalid_input(owner, opening_balance, message):
    with pytest.raises(ValueError, match=message):
        BankAccount(owner, opening_balance)


def test_deposit_increases_balance_and_transaction_count():
    account = BankAccount("Alice", 100)

    assert account.deposit(50) == 150.0
    assert account.balance == 150.0
    assert account.transaction_count == 1


@pytest.mark.parametrize("amount", [0, -1])
def test_deposit_rejects_non_positive_amount(amount):
    account = BankAccount("Alice", 100)

    with pytest.raises(ValueError, match="Amount must be greater than zero."):
        account.deposit(amount)


def test_withdraw_reduces_balance_and_transaction_count():
    account = BankAccount("Alice", 100)

    assert account.withdraw(40) == 60.0
    assert account.balance == 60.0
    assert account.transaction_count == 1


@pytest.mark.parametrize("amount", [0, -1])
def test_withdraw_rejects_non_positive_amount(amount):
    account = BankAccount("Alice", 100)

    with pytest.raises(ValueError, match="Amount must be greater than zero."):
        account.withdraw(amount)


def test_withdraw_rejects_insufficient_funds():
    account = BankAccount("Alice", 100)

    with pytest.raises(ValueError, match="Insufficient funds."):
        account.withdraw(150)


def test_transfer_moves_money_between_accounts():
    source = BankAccount("Alice", 100)
    target = BankAccount("Bob", 25)

    assert source.transfer_to(target, 40) == 60.0
    assert source.balance == 60.0
    assert target.balance == 65.0
    assert source.transaction_count == 1
    assert target.transaction_count == 1


def test_transfer_rejects_invalid_target():
    account = BankAccount("Alice", 100)

    with pytest.raises(TypeError, match="Target must be a BankAccount."):
        account.transfer_to("Bob", 10)


def test_transfer_propagates_withdraw_validation():
    source = BankAccount("Alice", 100)
    target = BankAccount("Bob", 25)

    with pytest.raises(ValueError, match="Insufficient funds."):
        source.transfer_to(target, 200)

    assert source.balance == 100.0
    assert target.balance == 25.0
    assert source.transaction_count == 0
    assert target.transaction_count == 0


def test_monthly_interest_applies_interest_and_records_transaction():
    account = BankAccount("Alice", 120)

    interest = account.monthly_interest(0.12)

    assert interest == pytest.approx(1.2)
    assert account.balance == pytest.approx(121.2)
    assert account.transaction_count == 1


def test_monthly_interest_rejects_negative_rate():
    account = BankAccount("Alice", 100)

    with pytest.raises(ValueError, match="Annual rate cannot be negative."):
        account.monthly_interest(-0.01)


def test_statement_for_empty_account_includes_no_transactions():
    account = BankAccount("Alice")

    assert account.statement() == (
        "Owner: Alice\n"
        "Balance: 0.00\n"
        "Transactions: 0\n"
        "No transactions."
    )


def test_statement_for_active_account_reports_balance_and_transaction_count():
    account = BankAccount("Alice", 100)
    account.deposit(25)

    assert account.statement() == (
        "Owner: Alice\n"
        "Balance: 125.00\n"
        "Transactions: 1"
    )
