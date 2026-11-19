from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import login_required

from app import db
from app.access import group_required
from app.services.manager_service import ManagerService


bp = Blueprint("manager", __name__, url_prefix="/manager")


@bp.get("/orders")
@login_required
@group_required
def orders():
    service = ManagerService(db.session)
    orders = service.get_orders()

    return render_template("manager/orders.html", orders=orders)


@bp.post("/orders/<int:order_id>/confirm")
@login_required
@group_required
def confirm_order(order_id):
    service = ManagerService(db.session)
    try:
        service.confirm_order(order_id)
        db.session.commit()
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    except Exception:
        db.session.rollback()
        raise
    else:
        flash("Заказ подтверждён.", "success")

    return redirect(url_for("manager.orders"))
