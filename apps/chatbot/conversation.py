"""Small, local conversation rules. Only a previous topic key crosses turns."""

import re
import unicodedata

from django.utils.translation import gettext as _
from django.utils.translation import gettext_noop


def normalize(text):
    text = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    return " ".join(re.sub(r"[^\w'\u0a00-\u0a7f]+", " ", text).split())


def matches(query, *phrases):
    # Keep English input usable on translated pages, without matching inside words.
    query = normalize(query)
    return any(query in (normalize(phrase), normalize(_(phrase))) for phrase in phrases)


def conversational_reply(message, previous):
    """Return a topic, a localized reply and an optional public route key."""
    query = normalize(message)
    if re.fullmatch(r"my name is [^\W\d_]+", query) or matches(
        query, gettext_noop("Nice to meet you")
    ):
        return (
            "introduction",
            _("Nice to meet you! How can I help with your move?"),
            None,
        )
    if matches(
        query,
        gettext_noop("Hi"),
        gettext_noop("Hello"),
        gettext_noop("Hey"),
        gettext_noop("Good morning"),
        gettext_noop("Good evening"),
        gettext_noop("Hi there"),
        gettext_noop("Hello there"),
    ):
        if previous:
            return (
                "greeting",
                _("Hello again! What would you like to know about your move?"),
                None,
            )
        return (
            "greeting",
            _("Hi there! Welcome to MoveMate. How can I help with your move today?"),
            None,
        )
    if matches(
        query,
        gettext_noop("How are you"),
        gettext_noop("How’s it going"),
        gettext_noop("How are you doing"),
    ):
        return (
            "small_talk",
            _("I’m doing well, thanks for asking! How’s your move going?"),
            None,
        )
    if matches(
        query,
        gettext_noop("Thanks"),
        gettext_noop("Thank you"),
        gettext_noop("Thanks a lot"),
        gettext_noop("Thank you so much"),
        gettext_noop("Many thanks"),
    ):
        return "thanks", _("You’re welcome! I’m happy to help."), None
    if matches(
        query,
        gettext_noop("Goodbye"),
        gettext_noop("Bye"),
        gettext_noop("See you"),
        gettext_noop("See you later"),
        gettext_noop("Thanks, bye"),
    ):
        return "farewell", _("Take care, and best of luck with your move!"), None
    if matches(
        query,
        gettext_noop("Who are you"),
        gettext_noop("What is your name"),
        gettext_noop("What can you do"),
        gettext_noop("What can you help with"),
        gettext_noop("What do you do"),
    ):
        return (
            "capabilities",
            _(
                "I’m MoveMate’s AI assistant. I can help you plan your move, explore services and find information about costs. What would you like to start with?"
            ),
            None,
        )
    if matches(
        query,
        gettext_noop("Human"),
        gettext_noop("Talk to a person"),
        gettext_noop("Can I speak to a human"),
        gettext_noop("Can I talk to a human"),
        gettext_noop("Can I talk to a person"),
        gettext_noop("I need a human"),
        gettext_noop("Talk to an agent"),
        gettext_noop("Speak to someone"),
        gettext_noop("Can I speak to someone"),
        gettext_noop("I want to talk to a human"),
        gettext_noop("Real person"),
    ):
        return (
            "human",
            _("You can reach the MoveMate team through our contact page."),
            "contact",
        )
    if matches(
        query,
        gettext_noop("Hi, I’m moving next month"),
        gettext_noop("Hello, I’m moving next month"),
        gettext_noop("I need help"),
        gettext_noop("Can you help me"),
        gettext_noop("Help"),
        gettext_noop("I need help moving"),
        gettext_noop("I need help with my move"),
        gettext_noop("I’m moving"),
        gettext_noop("I’m moving next month"),
        gettext_noop("I’m moving soon"),
        gettext_noop("I am moving next month"),
        gettext_noop("I am moving"),
        gettext_noop("I’m planning a move"),
        gettext_noop("Moving next month"),
        gettext_noop("I need to move"),
    ):
        return (
            "moving",
            _(
                "I’d be happy to help you prepare. Are you moving locally or to another city?"
            ),
            None,
        )
    if previous == "moving":
        if matches(
            query,
            gettext_noop("Local"),
            gettext_noop("Locally"),
            gettext_noop("A local move"),
            gettext_noop("Same city"),
            gettext_noop("In town"),
        ):
            return (
                "checklist_offer",
                _(
                    "For a local move, start with building access and the items you’ll need packed. Would you like a moving checklist?"
                ),
                None,
            )
        if matches(
            query,
            gettext_noop("Another city"),
            gettext_noop("Different city"),
            gettext_noop("Long distance"),
            gettext_noop("Out of town"),
            gettext_noop("To another city"),
        ):
            return (
                "checklist_offer",
                _(
                    "For a move to another city, start by comparing your move-out and move-in dates. Would you like a moving checklist?"
                ),
                None,
            )
    if previous == "checklist_offer":
        if matches(
            query,
            gettext_noop("Yes"),
            gettext_noop("Yes please"),
            gettext_noop("Sure"),
            gettext_noop("Okay"),
            gettext_noop("Please"),
            gettext_noop("Yes, thanks"),
        ):
            return (
                "preparation",
                _("Here’s a checklist to help you plan your move."),
                "checklist",
            )
        if matches(
            query,
            gettext_noop("No"),
            gettext_noop("No thanks"),
            gettext_noop("Not now"),
            gettext_noop("No thank you"),
        ):
            return "declined", _("No problem. What else would you like to know?"), None
    return None
