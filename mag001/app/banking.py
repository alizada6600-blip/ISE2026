from flask import Blueprint, g, render_template

from .auth import login_required
from .models import get_account_by_user_id, get_transactions_for_account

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
