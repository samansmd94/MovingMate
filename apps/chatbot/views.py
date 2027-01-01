from django.conf import settings
from django.core import signing
from django.core.cache import cache
from django.core.paginator import Paginator
from django.db import DatabaseError, transaction
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import render
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_safe
from redis.exceptions import RedisError

from apps.accounts.access import staff_required
from apps.accounts.models import AuditEvent
from apps.content.publication import catalog
from apps.core import analytics
from apps.quotes.forms import QuoteForm
from apps.quotes.submission import Conflict, digest, submit

from .knowledge import respond, suggested
from .models import Conversation, Turn


def limited(request):
    peer = request.META.get("REMOTE_ADDR", "")
    key = "chat:" + salted_hmac("chat.rate", peer).hexdigest()
    return not cache.add(key, 1, timeout=60) and cache.incr(key) > 30


def conversation(request):
    key = request.session.get("conversation")
    if key:
        return Conversation.objects.filter(
            key=key, expires_at__gt=timezone.now(), language=request.LANGUAGE_CODE
        ).first()
    return None


def quote_step(request, chat, action, context):
    form = QuoteForm(request.POST if action != "estimate" else None)
    context["form"] = form
    if action in {"estimate", "edit"} or not form.is_valid():
        return
    data = {name: form.cleaned_data[name] for name in form.Meta.fields}
    fingerprint = digest("chat.review", [str(chat.key), chat.language, data])
    if action == "review":
        context["review"] = signing.dumps(fingerprint, salt="chat.review")
        return
    try:
        approved = signing.loads(
            request.POST.get("review", ""), salt="chat.review", max_age=900
        )
        if not constant_time_compare(fingerprint, approved):
            raise signing.BadSignature
        lead = submit(
            data,
            [],
            chat.language,
            digest("chat.quote", str(chat.key)),
            origin="chatbot",
            analytics_source=analytics.source(request)
            if analytics.consent(request)
            else None,
        )
    except (Conflict, signing.BadSignature):
        form.add_error(None, _("Please review the highlighted fields."))
        return
    except DatabaseError:
        form.add_error(None, _("We couldn’t save your request. Please try again."))
        return
    Conversation.objects.filter(pk=chat.pk).update(quote=lead)
    request.session["quote_reference"] = str(lead.reference)
    context["reference"] = lead.customer_reference


@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def chat(request):
    if not settings.CMS_ENABLED or request.META.get("MOVEMATE_EXTERNAL_DEMO"):
        raise Http404
    current = conversation(request)
    context = {"chat": current, "topics": suggested()}
    if request.method == "POST":
        if request.FILES:
            return HttpResponseBadRequest()
        try:
            if limited(request):
                return HttpResponse(status=429)
        except (RedisError, ValueError, OSError):
            return HttpResponse(status=503)
        action = request.POST.get("action")
        if action == "start" and request.POST.get("consent") == "yes":
            if not current:
                current = Conversation.objects.create(language=request.LANGUAGE_CODE)
                request.session["conversation"] = str(current.key)
            context["chat"] = current
        elif not current:
            return HttpResponseBadRequest()
        elif action == "ask":
            message = request.POST.get("message", "").strip()
            topic = request.POST.get("topic", "")
            if len(message) > 400 or (not message and topic not in context["topics"]):
                return HttpResponseBadRequest()
            site = catalog(request)
            with transaction.atomic():
                locked = Conversation.objects.select_for_update().get(pk=current.pk)
                if locked.turns.count() >= 40:
                    return HttpResponse(status=429)
                previous = (
                    locked.turns.order_by("-pk").values_list("topic", flat=True).first()
                )
                topic, text, source, links = respond(message, topic, site, previous)
                turn = Turn.objects.create(
                    conversation=locked, topic=topic, source=source
                )
            context.update(
                answer=text,
                question=message or context["topics"][topic],
                sent_at=turn.created_at,
                links=links,
            )
        elif action in {"estimate", "edit", "review", "confirm"}:
            quote_step(request, current, action, context)
        elif action == "restart":
            request.session.pop("conversation", None)
            context["chat"] = None
        else:
            return HttpResponseBadRequest()
    template = (
        "chatbot/body.html"
        if request.headers.get("X-Chat-Panel") == "1"
        else "chatbot/page.html"
    )
    return render(request, template, context)


@staff_required
@require_safe
def conversations(request):
    listing = (
        Conversation.objects.filter(expires_at__gt=timezone.now())
        .select_related("quote")
        .prefetch_related("turns__source__entry")
    )
    page = Paginator(listing, 25).get_page(request.GET.get("page"))
    AuditEvent.record(request.user, "conversations_viewed")
    return render(request, "chatbot/history.html", {"pages": page})
