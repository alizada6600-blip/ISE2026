from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .models import (
    get_account_by_user_id,
    get_transactions_for_account,
    get_beneficiaries,
    add_beneficiary,
    remove_beneficiary,
    get_beneficiary_for_user,
    get_account_by_number,
)

bp = Blueprint("banking", __name__)


@bp.route("/dashboard")
@login_required
def dashboard():
    account = get_account_by_user_id(g.user["id"])
    recent = get_transactions_for_account(account["id"], limit=5) if account else []
    return render_template("dashboard.html", account=account, recent_transactions=recent)


@bp.route("/history")
@login_required
def history():
    account = get_account_by_user_id(g.user["id"])
    transactions = get_transactions_for_account(account["id"]) if account else []
    return render_template("history.html", account=account, transactions=transactions)


@bp.route("/beneficiaries", methods=("GET", "POST"))
@login_required
def beneficiaries():
    account = get_account_by_user_id(g.user["id"])
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            name = request.form.get("beneficiary_name", "").strip()
            account_number = request.form.get("beneficiary_account_number", "").strip()
            error = None
            if not name:
                error = "Beneficiary name is required."
            elif not account_number:
                error = "Beneficiary account number is required."
            elif not account_number.isdigit() or len(account_number) < 8:
                error = "Beneficiary account number must be numeric (at least 8 digits)."
            elif account and account_number == account["account_number"]:
                error = "You cannot add your own account as a beneficiary."
            else:
                target = get_account_by_number(account_number)
                if target is None:
                    error = "No account found with that account number in this system."
            if error:
                flash(error, "error")
            else:
                try:
                    add_beneficiary(g.user["id"], name, account_number)
                    flash("Beneficiary added successfully.", "success")
                except Exception:
                    flash("Could not add beneficiary (it may already exist).", "error")
            return redirect(url_for("banking.beneficiaries"))

        if action == "remove":
            beneficiary_id = request.form.get("beneficiary_id")
            if not beneficiary_id:
                flash("Invalid beneficiary selection.", "error")
            else:
                owned = get_beneficiary_for_user(g.user["id"], beneficiary_id)
                if not owned:
                    flash("Beneficiary not found.", "error")
                else:
                    remove_beneficiary(g.user["id"], beneficiary_id)
                    flash("Beneficiary removed.", "success")
            return redirect(url_for("banking.beneficiaries"))

    items = get_beneficiaries(g.user["id"])
    return render_template("beneficiaries.html", beneficiaries=items, account=account)
