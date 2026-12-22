from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import Case, Event, Visit

S = Case.State
V = Visit.Status
TRANSITIONS = {
    S.NEW: {Case.Kind.SALES: [S.CONTACTED, S.LOST], Case.Kind.REPAIR: [S.TRIAGED, S.CANCELLED]},
    S.CONTACTED: {Case.Kind.SALES: [S.QUOTED, S.LOST]},
    S.QUOTED: {Case.Kind.SALES: [S.WON, S.LOST]},
    S.TRIAGED: {Case.Kind.REPAIR: [S.CANCELLED]},
    S.SCHEDULED: {Case.Kind.REPAIR: [S.EN_ROUTE, S.CANCELLED]},
    S.EN_ROUTE: {Case.Kind.REPAIR: [S.ON_SITE, S.CANCELLED]},
    S.ON_SITE: {Case.Kind.REPAIR: [S.COMPLETED, S.CANCELLED]},
}
VISIT_STATES = {S.EN_ROUTE: V.EN_ROUTE, S.ON_SITE: V.ON_SITE, S.COMPLETED: V.COMPLETED, S.CANCELLED: V.CANCELLED}
LIVE_VISIT = (V.BOOKED, V.EN_ROUTE, V.ON_SITE)


def is_manager(user):
    return user.is_authenticated and user.groups.filter(name="Managers").exists()


def scoped_cases(user):
    cases = Case.objects.all()
    if user.is_superuser:
        return cases
    return cases.filter(Q(manager=user) | Q(manager__isnull=True))


def event(case, actor, title, detail="", reported_at=None):
    return Event.objects.create(
        case=case, actor=actor,
        actor_name=(actor.get_full_name() or actor.get_username()) if actor else "",
        title=title, detail=detail, reported_at=reported_at or timezone.now(),
    )


def targets(case):
    return [(value, value.label) for value in TRANSITIONS.get(case.status, {}).get(case.kind, [])]


def ensure_owner(case, user):
    if not user.is_superuser and case.manager_id != user.pk:
        raise ValidationError("Сначала возьмите заявку в работу.")


@transaction.atomic
def transition(case_id, user, data):
    case = scoped_cases(user).select_for_update().get(pk=case_id)
    ensure_owner(case, user)
    target = S(data["target"])
    if target not in dict(targets(case)):
        raise ValidationError("Статус изменился. Проверьте карточку и повторите действие.")
    if data["reported_at"] and data["reported_at"] < case.created_at - timedelta(minutes=1):
        raise ValidationError("Время события не может быть раньше создания заявки.")
    if case.kind == Case.Kind.REPAIR and target in VISIT_STATES:
        active = case.visits.filter(status__in=LIVE_VISIT).first()
        if active:
            active.status = VISIT_STATES[target]
            active.save(update_fields=["status"])
        elif target != S.CANCELLED:
            raise ValidationError("Сначала назначьте мастера.")
    title = f"{case.get_status_display()} → {target.label}"
    case.status = target
    if case.is_closed:
        case.outcome = data["note"]
        case.next_action = ""
    case.save(update_fields=["status", "outcome", "next_action", "updated_at"])
    event(case, user, title, data["note"], data["reported_at"])
