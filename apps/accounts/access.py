from functools import wraps
from time import time

from django.conf import settings
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.views.decorators.cache import never_cache

from .models import AuditEvent, StaffFactor


def staff_required(view):
    @never_cache
    @login_required(login_url="staff_login")
    @wraps(view)
    def guarded(request, *args, **kwargs):
        user = request.user
        if not user.is_active or not user.is_staff:
            raise PermissionDenied
        now = int(time())
        session = request.session
        if (
            not session.get("mfa_generation")
            or now - session.get("verified_at", 0) >= settings.STAFF_SESSION_SECONDS
            or now - session.get("last_active", 0) >= settings.STAFF_IDLE_SECONDS
            or not StaffFactor.objects.filter(
                user=user,
                enrolled_at__isnull=False,
                generation=session["mfa_generation"],
            ).exists()
        ):
            AuditEvent.record(user, "staff_session_rejected")
            logout(request)
            return redirect("staff_login")
        session["last_active"] = now
        return view(request, *args, **kwargs)

    return guarded
