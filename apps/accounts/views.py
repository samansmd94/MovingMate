from time import time

from cryptography.fernet import InvalidToken
from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils.crypto import salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_POST
from redis.exceptions import RedisError

from . import mfa
from .models import AuditEvent, User


def limited(request, identity):
    # Only the connected peer is trusted. Account limits also apply across peers.
    stage = identity.split(":", 1)[0]
    peer = request.META.get("REMOTE_ADDR", "")
    for value in (f"{stage}:peer:{peer}", identity):
        key = "staff:" + salted_hmac("staff.rate", value).hexdigest()
        if not cache.add(key, 1, timeout=300) and cache.incr(key) > 8:
            return True
    return False


@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def sign_in(request):
    form = AuthenticationForm(
        request, request.POST if request.method == "POST" else None
    )
    if request.method == "POST":
        name = User.normalize_username(request.POST.get("username", ""))
        try:
            if limited(request, "password:" + name):
                AuditEvent.record(None, "login_limited")
                return HttpResponse("Please try again later.", status=429)
            if form.is_valid() and form.get_user().is_staff:
                user = form.get_user()
                request.session.flush()
                request.session["pending_staff"] = user.pk
                request.session["pending_at"] = int(time())
                request.session["pending_hash"] = user.get_session_auth_hash()
                request.session.set_expiry(300)
                return redirect("staff_mfa")
            AuditEvent.record(None, "login_failed")
            form.add_error(None, "Invalid staff credentials.")
        except (RedisError, ValueError):
            return HttpResponse("Sign-in temporarily unavailable.", status=503)
    return render(request, "login.html", {"form": form})


@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def challenge(request):
    session = request.session
    user = User.objects.filter(
        pk=session.get("pending_staff"), is_staff=True, is_active=True
    ).first()
    if (
        not user
        or int(time()) - session.get("pending_at", 0) >= 300
        or user.get_session_auth_hash() != session.get("pending_hash")
    ):
        session.flush()
        return redirect("staff_login")
    error = ""
    try:
        factor = mfa.factor_for(user)
        if request.method == "POST":
            if limited(request, f"mfa:{user.pk}"):
                AuditEvent.record(user, "mfa_limited")
                return HttpResponse("Please try again later.", status=429)
            result = mfa.verify(user, request.POST.get("code", "").strip())
            if result:
                factor, codes = result
                session.flush()
                login(
                    request, user, backend="django.contrib.auth.backends.ModelBackend"
                )
                session.set_expiry(settings.STAFF_SESSION_SECONDS)
                session.update(
                    {
                        "verified_at": int(time()),
                        "last_active": int(time()),
                        "mfa_generation": str(factor.generation),
                    }
                )
                AuditEvent.record(user, "login_success")
                if codes:
                    return render(request, "staff_mfa.html", {"codes": codes})
                return redirect("dashboard")
            AuditEvent.record(user, "mfa_failed")
            error = "Invalid or already used code."
        context = {"error": error}
        if not factor.enrolled_at:
            context.update(mfa.enrollment(factor))
        return render(request, "staff_mfa.html", context)
    except (RedisError, InvalidToken, ValueError):
        return HttpResponse("Verification temporarily unavailable.", status=503)


@never_cache
@require_POST
def sign_out(request):
    if request.user.is_authenticated:
        AuditEvent.record(request.user, "logout")
    logout(request)
    return redirect("home")
