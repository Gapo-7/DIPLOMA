from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import Event, SalesLead, ServiceCase, Visit

Sale = SalesLead.State
Repair = ServiceCase.State
V = Visit.Status
TRANSITIONS = {
    SalesLead: {
        Sale.NEW: [Sale.CONTACTED, Sale.LOST],
        Sale.CONTACTED: [Sale.QUOTED, Sale.LOST],
        Sale.QUOTED: [Sale.WON, Sale.LOST],
    },
    ServiceCase: {
        Repair.NEW: [Repair.TRIAGED, Repair.CANCELLED],
        Repair.TRIAGED: [Repair.CANCELLED],
        Repair.SCHEDULED: [Repair.EN_ROUTE, Repair.CANCELLED],
        Repair.EN_ROUTE: [Repair.ON_SITE, Repair.CANCELLED],
        Repair.ON_SITE: [Repair.COMPLETED, Repair.CANCELLED],
    },
}
VISIT_STATES = {
    Repair.EN_ROUTE: V.EN_ROUTE, Repair.ON_SITE: V.ON_SITE,
    Repair.COMPLETED: V.COMPLETED, Repair.CANCELLED: V.CANCELLED,
}
LIVE_VISIT = (V.BOOKED, V.EN_ROUTE, V.ON_SITE)


def is_manager(user):
    return user.is_authenticated and user.groups.filter(name="Managers").exists()


def scoped(model, user):
    """Requests of one table that the user may see."""
    if user.is_superuser:
        return model.objects.all()
    return model.objects.filter(Q(manager=user) | Q(manager__isnull=True))


def event(item, actor, title, detail="", reported_at=None):
    owner = "sales_lead" if isinstance(item, SalesLead) else "service_case"
    return Event.objects.create(
        **{owner: item}, actor=actor,
        actor_name=(actor.get_full_name() or actor.get_username()) if actor else "",
        title=title, detail=detail, reported_at=reported_at or timezone.now(),
    )


def move_visit(case, target):
    if target not in VISIT_STATES:
        return
    visit = case.visits.filter(status__in=LIVE_VISIT).first()
    if visit:
        visit.status = VISIT_STATES[target]
        visit.save(update_fields=["status"])
    elif target != Repair.CANCELLED:
        raise ValidationError("Сначала назначьте мастера.")


@transaction.atomic
def transition(model, pk, user, target, note="", reported_at=None):
    item = scoped(model, user).select_for_update().get(pk=pk)
    if not user.is_superuser and item.manager_id != user.pk:
        raise ValidationError("Сначала возьмите заявку в работу.")
    if target not in TRANSITIONS[model].get(item.status, []):
        raise ValidationError("Такой переход статуса невозможен.")
    if reported_at and reported_at < item.created_at - timedelta(minutes=1):
        raise ValidationError("Время события не может быть раньше создания заявки.")
    target = model.State(target)
    note = note.strip()
    if target in model.closed_states and not note:
        raise ValidationError("Укажите итог или причину закрытия.")
    if model is ServiceCase:
        move_visit(item, target)
    title = f"{item.get_status_display()} → {target.label}"
    item.status = target
    if item.is_closed:
        item.outcome = note
        item.next_action = ""
    item.save(update_fields=["status", "outcome", "next_action", "updated_at"])
    event(item, user, title, note, reported_at)
    return item
