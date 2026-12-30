from django.utils.translation import gettext_lazy as _

SERVICE_GUIDES = {
    "residential-moving": (
        _("Plan the first hour at home"),
        _(
            "Ask the building manager about elevator times and loading access. Mark fragile boxes and decide where large furniture belongs. Arrange a quiet spot for children and pets while doors are open."
        ),
        _("What should I unpack first?"),
        _(
            "Keep bedding, toiletries and a change of clothes together. Label that box for the bedroom so you can find it before unpacking the rest."
        ),
    ),
    "commercial-moving": (
        _("Keep teams working"),
        _(
            "Ask each department to list desks, equipment and files by destination. Confirm both buildings’ access hours. Schedule the teams that need to reopen first and allow time for testing."
        ),
        _("Who prepares computers?"),
        _(
            "Ask your IT team to back up files, label cables and decide who disconnects and reconnects each device. Keep a contact list for the first day back."
        ),
    ),
    "packing-services": (
        _("Choose what to pack"),
        _(
            "Discuss help with every room or just the kitchen and fragile items. Use sturdy boxes, wrap pieces separately and fill gaps. Label each box with its room and a short contents list."
        ),
        _("Are supplies included?"),
        _(
            "Ask which materials are included in your estimate. Mention unusual shapes before packing and keep medications and documents in your own bag."
        ),
    ),
    "storage-services": (
        _("Bridge the gap between homes"),
        _(
            "Number boxes and record what goes into storage. Separate anything you may need during the gap. Share a likely duration and ask how a change of dates would affect your estimate."
        ),
        _("Can I collect one box early?"),
        _(
            "Before arranging storage, ask how access works, what notice is needed and whether separate collection or delivery changes the cost."
        ),
    ),
    "junk-removal": (
        _("Sort before moving day"),
        _(
            "Group reusable furniture separately from household items for removal. Check donation and recycling options first. Count the pieces and identify stairs or tight corners on the way out."
        ),
        _("What needs separate arrangements?"),
        _(
            "Keep paint, batteries and unknown liquids apart. Check local disposal guidance and confirm what can be collected before including any item in the plan."
        ),
    ),
    "specialty-moving": (
        _("Measure the whole route"),
        _(
            "Measure the item with handles and legs in place. Compare its width, height and depth with doorways, stair landings and elevator doors at both ends. Flag fragile surfaces and removable parts."
        ),
        _("Can you move a heavy item?"),
        _(
            "Share the approximate weight and any tight turns. Ask for an assessment of handling and access before confirming the estimate or moving date."
        ),
    ),
    "long-distance-moving": (
        _("Coordinate both ends"),
        _(
            "For a move between BC and Alberta, list each stop and the access hours at both addresses. Number your boxes and keep a copy of the inventory. Agree on a contact for any timing changes."
        ),
        _("What travels with me?"),
        _(
            "Keep documents, keys, medication and enough clothing for your own journey. Discuss arrival windows and a backup plan if your new home is not ready."
        ),
    ),
}

CITY_GUIDES = dict(
    zip(
        (
            "vancouver",
            "burnaby",
            "surrey",
            "richmond",
            "coquitlam",
            "north-vancouver",
            "west-vancouver",
        ),
        (
            _(
                "If the elevator is shared, ask how long you can use it. Pack by room and mark the first load so you can make the most of the reserved time."
            ),
            _(
                "Walk the route with an empty cart. If a door locks behind you, ask the building manager who can provide access on moving day."
            ),
            _(
                "If you are collecting furniture from a second address, list those pieces separately. Confirm who will be there and which stop comes first."
            ),
            _(
                "Check whether the loading door needs a key or a code. Arrange access with the building manager and keep private codes out of the quote form."
            ),
            _(
                "For wet weather, choose a dry staging spot near the entrance. Ask how to protect floors and keep the path clear of loose coverings."
            ),
            _(
                "Compare the pickup window with the time you can collect your new keys. If there is a gap, discuss temporary storage before setting the schedule."
            ),
            _(
                "Compare the front and side entrances. Note the narrowest turn on each path and ask whether furniture legs should come off before loading."
            ),
        ),
        strict=True,
    )
)
