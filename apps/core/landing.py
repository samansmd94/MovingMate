"""Original moving guidance. Each entry has a headline and five editorial paragraphs."""

from django.utils.translation import gettext_lazy as _

HOME_SERVICES = {
    "residential-moving": (
        _("Residential movers in Vancouver"),
        _(
            "The first question we ask about your move is what needs to be ready when you arrive. For one household that might be a bed in a new apartment before the first night. For another it is a kitchen that can be used while the rest of the house is still in boxes. Tell MoveMate what matters first, and we can discuss a loading order that makes the first evening easier."
        ),
        _(
            "An apartment move often starts with a conversation about the building. Ask the manager which entrance to use, when a lift is available and how far the vehicle can get from the door. If you have a storage locker, include its contents in your list. A small suite with a full locker and a long corridor can take more handling than its floor plan suggests."
        ),
        _(
            "In a condo, the two buildings may offer different time windows. Share both before setting the date. If the old unit must be empty before you can enter the new one, ask about temporary storage. For a house move, include the garage, basement, garden furniture and anything on an upper floor. Note the side entrance if it offers a straighter path for a sectional."
        ),
        _(
            "For a larger household, work room by room. Decide which pieces stay, which go to another address and which need special attention. If the dining table has removable legs, ask who will take them off and put them back. Keep the hardware together and mark the bag with the name of the piece. Discuss packing supplies and any help you want with glassware before the estimate is prepared."
        ),
        _(
            "On moving day, walk through the rooms with the team before loading. Point out fragile items and anything that should stay behind. Confirm the destination and who will meet the vehicle after transport. At unloading, use the same room names on your floor plan and on each box. That gives everyone a clear place to put the furniture and leaves the hall free for the next load."
        ),
    ),
    "commercial-moving": (
        _("Office and commercial movers in Vancouver"),
        _(
            "A change of address affects more than desks. It changes where staff pick up calls, where deliveries go and how a customer finds the right door. Start your conversation with MoveMate by naming the work that needs to resume first. A small practice, a busy office and a shop with stock in the back room each need a different order of work."
        ),
        _(
            "Choose a coordinator for each department. Have them mark the new location of each desk, cabinet and shared printer on a floor plan. Give each room a short code and use it on the furniture and cartons. If two teams share equipment, assign one person to check it at both ends so the inventory does not count it twice."
        ),
        _(
            "Before anyone packs a workstation, ask your IT lead to decide how files will be backed up and tested. Keep cables with the right device and identify the person responsible for disconnecting it. Agree on a separate process for confidential records. The moving list can identify a cabinet without showing the contents of a client file."
        ),
        _(
            "Compare the loading access at both buildings with your working hours. Ask about shared elevators, visitor entry and the space available for staging. If the reception team must stay available, discuss moving its equipment last and setting it up first. Plan time for a test call and a working internet connection before relying on the new office."
        ),
        _(
            "For your estimate, include the number of workstations, the furniture that may need taking apart and any extra stops. Separate packing time from the time needed for loading, travel and unloading. Ask how a change to the access window would affect staffing. A staged relocation can reduce disruption, but the timing still depends on the work and the people available."
        ),
    ),
}

SPECIAL_SERVICES = {
    "packing-services": (
        _("Packing help for Vancouver moves"),
        _(
            "You may have time to pack the bedrooms but want help with the kitchen. Tell MoveMate which rooms are ready and which still need work. A partial packing request can be as specific as the dishes, glassware and small appliances on one counter. For a whole home, start with the rooms you use least so daily routines can continue."
        ),
        _(
            "Set aside a clear work surface. Check the seams of reused boxes and choose a size you can manage. Put heavy books in smaller cartons and reserve larger ones for light bedding. Wrap each fragile piece on its own and cushion the spaces between pieces so objects do not knock against each other."
        ),
        _(
            "Agree on destination labels before packing. If two people call different rooms the office, use a short description such as the room beside the stairs. Mark the top and one side so the label remains readable when boxes are stacked. Keep a separate inventory for anything that should stay private."
        ),
        _(
            "On moving day, keep the first-night box and your personal bag separate. Tell the team which cartons are ready to load and which still need attention. If a lamp has a delicate shade or a frame has loose glass, discuss how to prepare it before closing the box."
        ),
        _(
            "The estimate depends on how much is left to pack, how delicate it is and whether materials are needed. List what you already have and ask who will supply the rest. If you also want help unpacking, agree on the rooms and tasks separately."
        ),
    ),
    "storage-services": (
        _("Moving and temporary storage in Vancouver"),
        _(
            "When keys change hands on different days, a direct move may leave you with nowhere to put the furniture. Tell MoveMate when the old place must be empty and when you can enter the new one. With those dates in view, you can discuss temporary storage and what happens if either handover moves."
        ),
        _(
            "Start with two lists. The first is for items you will need between addresses, including a change of clothes, chargers, keys and paperwork. The second is for items that can wait. If you need a desk for remote work, mark that separately instead of packing it with furniture you will not use until arrival."
        ),
        _(
            "For a business move, separate equipment needed to reopen from archived material. Use numbered labels and keep a private list of contents. Ask about access restrictions, storage conditions and any limits on the items that can be held. Confirm the arrangement before sending anything sensitive."
        ),
        _(
            "Discuss the loading and return plan as two separate trips. A box going into storage might leave from a house and return to an apartment with a reserved elevator. Share the access details for each trip and ask how far ahead you need to arrange the second delivery."
        ),
        _(
            "Ask for the estimate to distinguish transport, handling and time in storage. Check how a shorter or longer stay affects the total. If the date is uncertain, agree on who will confirm the next step and how you can reach them."
        ),
    ),
    "junk-removal": (
        _("Furniture and junk removal in Vancouver"),
        _(
            "Before you pay to move something, decide whether it belongs in the new space. Measure the room and compare it with the furniture you already own. If a second sofa would block a doorway, ask MoveMate about removing it before the rest of the household is packed."
        ),
        _(
            "Start with the pieces that have another use. A desk might suit a relative or a donation organization. Check what the recipient can take and when they can collect it. Keep those arrangements separate from the items you want to discuss for removal."
        ),
        _(
            "For a household or office clear-out, list each large item and the number of smaller boxes. Mention anything that needs special disposal and ask about appropriate local options. Remove private papers from drawers and follow your own secure process for devices and business records."
        ),
        _(
            "Check the path from each item to the loading point. A cabinet in the basement may need a different approach from one beside the door. Ask about disassembly before taking it apart. On collection day, mark pieces to keep and walk through the list together before anything leaves."
        ),
        _(
            "For an estimate, state the quantity, size, access and number of stops. Ask whether collection can be coordinated with your move and which items need separate arrangements. Confirm the scope before relying on a single total for both jobs."
        ),
    ),
    "specialty-moving": (
        _("Specialty moving in Vancouver"),
        _(
            "A long table may fit through a door and still be difficult to turn onto a landing. A light piece with a delicate finish can need more preparation than a heavier one. Describe your item to MoveMate before choosing a date so we can discuss the handling and access it needs."
        ),
        _(
            "Measure the piece as it stands, including handles and legs. Write down any parts that can be removed and whether you have the original instructions. Note the approximate weight if known. If a part is loose or the piece needs to remain upright, mention that before anyone plans to lift it."
        ),
        _(
            "Walk the route at both properties. Measure the opening with the door fully open and check the hallway beyond it. Look for tight turns, railings and changes in floor height. Compare the front entrance with a side door and ask the building manager whether an alternative path is available."
        ),
        _(
            "If a piece is especially heavy or fragile, ask for a separate assessment. Confirm what preparation, staff and equipment would be required and whether the work can be accepted. Avoid dismantling a piece without checking the instructions and agreeing who will put it back together."
        ),
        _(
            "For the estimate, separate the item from the general inventory. Include the distance to the vehicle at both ends, stairs, any extra packing and the final placement. A clear plan for unloading can be as important as the initial lift."
        ),
    ),
    "long-distance-moving": (
        _("Long-distance movers from Vancouver"),
        _(
            "Moving to another city means coordinating two addresses and your own journey. Tell MoveMate when you need to leave, when you can get into the new property and who will be there to receive the load. For a move between British Columbia and Alberta, start with the dates that cannot change and the ones that can."
        ),
        _(
            "Build the inventory by room. Include the garage, storage locker and outdoor furniture, then mark the pieces that need special handling. Give each carton a number and keep a copy of the list with you. If something will be collected from a second address, put it in a separate group."
        ),
        _(
            "Discuss the packing plan before loading. A box that will be handled more than once should have a clear destination label and enough protection for its contents. Keep your own travel bag separate. Agree on the order of collection, who checks the inventory and how changes will be communicated."
        ),
        _(
            "The unloading plan starts at the destination door. Ask about parking, elevator reservations and access hours, then compare them with your travel arrangements. If someone else is receiving the load, share a room plan and an agreed contact method. Discuss temporary storage if the new home will not be ready."
        ),
        _(
            "For a useful estimate, include the route, inventory, packing needs, access at both ends and any extra stops. Ask which timing assumptions are included and what changes if a key handover slips. Confirm transport and delivery arrangements separately before making plans around them."
        ),
    ),
}

CITY_LANDINGS = {
    "vancouver": (
        _("Vancouver movers for homes and offices"),
        _(
            "A downtown apartment and a house with a driveway can be only a short trip apart, yet the loading plans may look entirely different. At MoveMate we start with the two entrances. Tell us where the boxes will leave the building, where the furniture needs to end up and which part of the day is fixed."
        ),
        _(
            "For a condo move, ask whether the elevator and the loading area can be used at the same time. A reservation for one may leave you waiting for the other. If there are two entrances, walk both paths and choose the one that leaves enough room to turn a sofa. Check the same details at the other address."
        ),
        _(
            "For a house, start with the largest item on each floor. Decide whether it needs to travel through the main hall or a side entrance. Ask about furniture preparation and reassembly before you move the smaller pieces into the hallway. That keeps the path open while you finish packing."
        ),
        _(
            "An office relocation can involve a different set of priorities. If clients need to reach a reception desk on the first morning, mark those cartons clearly. Have the person responsible for building access meet the team at loading and arrange a separate contact for the destination."
        ),
        _(
            "A Vancouver estimate starts with the scope of the work. Include the number of rooms, loading distance, access windows, bulky furniture and packing help. If a date is still tentative, tell us which details are confirmed and what you are waiting to hear from the building manager."
        ),
    ),
    "burnaby": (
        _("Burnaby moving services for homes and businesses"),
        _(
            "The distance between a Burnaby apartment and the loading area can matter as much as the trip across town. A cart may have to pass several doors before it reaches your unit. Walk the route before requesting an estimate and note where you need help with doors, turns or changes in level."
        ),
        _(
            "Ask your building contact whether the elevator opens directly onto the loading floor. If a second lift or a different entrance is needed, include that in the plan. For a condo with a locker, match each locker item to a room in the new home before packing begins."
        ),
        _(
            "When leaving a house, check whether garden furniture or tools will travel with you. Separate anything that needs special disposal. If the new apartment has less room, discuss storage or removal before packing a piece you may not be able to use."
        ),
        _(
            "For a business move, label boxes by the team receiving them. Choose a staging area that does not block the common entrance. Ask each department to confirm its own inventory before the loading window begins, particularly if supplies are stored away from the workstations."
        ),
        _(
            "When you contact MoveMate, describe both routes from the vehicle to the rooms. List furniture that needs assessment, cartons that need packing and any limits on loading time. Ask how those details affect the number of people needed and the estimate."
        ),
    ),
    "surrey": (
        _("Moving a home or business in Surrey"),
        _(
            "A move across Surrey may involve a second pickup, a stop at storage or a separate delivery for a family member. Instead of starting with a single box count, list what goes to each address. Tell MoveMate which stop has the least flexibility so we can discuss the order of the trip."
        ),
        _(
            "For a townhouse, measure the space around each landing. A dresser may fit through the door but need more room at the top of the stairs. Ask whether removing drawers or legs would help and who can prepare the piece. Keep the hardware labelled for the correct destination."
        ),
        _(
            "If an apartment or condo is one of the stops, check the available elevator times first. For a house, note the distance from a possible parking spot to the door. If a key handover is uncertain, make a backup plan rather than assuming someone will be able to open the building."
        ),
        _(
            "A business splitting supplies between a new office and a storage space needs clear destination labels. Use a short code on every carton and a separate list for each stop. Check that the right person can receive the items and that the loading area is available."
        ),
        _(
            "The estimate should reflect the stops, travel, loading time and any requested packing. Share the order of the addresses, the quantity at each one and any items needing special attention. Ask what changes if a stop is added after the initial discussion."
        ),
    ),
}

MORE_CITIES = {
    "richmond": (
        _("Richmond movers for apartments and offices"),
        _(
            "For a Richmond move, start at the entrance you actually use. The front lobby may be convenient for visitors, while a different door could make moving furniture easier. Ask your building contact which path is suitable and let MoveMate know how far it is from a possible loading spot."
        ),
        _(
            "For a condo or apartment, ask whether the route crosses a parking garage. Check the entrance height and whether there is an alternative if the vehicle cannot use it. Arrange elevator access around that decision so the team knows where the first boxes should go."
        ),
        _(
            "For a house move, decide which doors give the best access to the largest rooms. A partly packed kitchen can slow the first load if cartons are mixed with everyday supplies. Ask about help with fragile items and set aside what you will need for the first meal."
        ),
        _(
            "If your business receives deliveries, coordinate the move with the people who use the same loading area. Ask when stock can be moved without interfering with incoming supplies. Label the first items needed at the new location and agree on who checks them after unloading."
        ),
        _(
            "To prepare an estimate, include the loading path, parking options, elevator access and items that need extra handling. A longer walk or a second trip can change the work even if the addresses are close. Confirm which arrangements are possible before choosing a date."
        ),
    ),
    "coquitlam": (
        _("Coquitlam moving and packing services"),
        _(
            "A Coquitlam move can start with a simple question about the driveway. Where can a vehicle stop, and how will the largest piece reach the door? Share the route with MoveMate, including any slope, steps or tight turn. A few measurements can make the first planning conversation much more useful."
        ),
        _(
            "If you are moving out of a house, compare the garage and front door. A straight path may be easier for a long table, while a side entrance could work better for boxes. Check the width with the doors fully open and ask about dismantling before moving furniture."
        ),
        _(
            "For an apartment or condo, ask about the route from the elevator to the vehicle. If part of the path is outside, think about how to keep cartons dry. Pack room by room and discuss materials for delicate pieces that will be handled more than once."
        ),
        _(
            "A business changing premises can use the same approach for bulky shelving or desks. Measure the path to the receiving room, then identify the equipment that should arrive first. Ask the person responsible for the new space to confirm that the delivery path is clear."
        ),
        _(
            "When requesting an estimate, describe the steps and access at both addresses. Include the number of large items, the packing work left to do and any storage needs. Ask how the team would handle a change in weather or a different loading point."
        ),
    ),
    "north-vancouver": (
        _("Moving to or from North Vancouver"),
        _(
            "For a move between North Vancouver and another part of Metro Vancouver, plan around the two handovers. A morning pickup and an afternoon key collection may leave enough room for the trip, but neither tells you when unloading can begin. Give MoveMate both windows and explain which can change."
        ),
        _(
            "For a condo or apartment, check when someone can open the loading door and reserve the elevator if required. Ask how to adjust a window if the other building changes its schedule. Keep the manager’s contact details handy and avoid sending private entry codes with your quote request."
        ),
        _(
            "For a house, note the route from the street to each floor. Decide whether the basement contents should travel with the main load. If a garden table needs dismantling, ask what preparation is expected and where it should be reassembled at the new address."
        ),
        _(
            "For an office move, confirm who can receive equipment if the original coordinator is still at the old location. Send both teams the same inventory and label the equipment that needs to be available first. Agree on a contact for any delay before the first load leaves."
        ),
        _(
            "For an estimate, list the addresses, the number of stops, access limits and the work still needed for packing. If the two schedules do not match, ask about storage or a revised sequence. Confirm the final arrangements once you know when the destination is ready."
        ),
    ),
    "west-vancouver": (
        _("West Vancouver home and office moving"),
        _(
            "Before a West Vancouver move, compare the route to the front door with the route to a side entrance. A short set of steps or a narrow gate can change the way a large item is handled. Tell MoveMate which pieces are difficult to turn and where you would like them placed."
        ),
        _(
            "For a house, check the approach from a possible parking spot. Record the width of gates, the longest stretch of path and any stairs leading to an upper floor. If a sofa can be separated into sections, ask who will prepare it and how to keep the parts together."
        ),
        _(
            "For an apartment or condo, check the elevator opening and the hallway immediately beyond it. Make a note of anything that might need to be unpacked in a different room. Discuss extra wrapping for fragile surfaces before arranging loading."
        ),
        _(
            "If you are moving a business, decide which furniture and supplies belong at the new address. Separate the pieces you plan to keep from those you want to discuss for removal. A labelled floor plan helps the team place desks without blocking the next delivery."
        ),
        _(
            "To request an estimate, include measurements, stairs, parking distance and any help with packing or furniture preparation. Mention any items that may need a separate assessment. Confirm the unloading route as carefully as the route out of your old home."
        ),
    ),
}

LANDINGS = HOME_SERVICES | SPECIAL_SERVICES | CITY_LANDINGS | MORE_CITIES

CITY_QUESTIONS = {
    "vancouver": (
        _("What if my Vancouver building has two loading entrances?"),
        _(
            "Ask which entrance serves your unit and whether a vehicle can wait there during your elevator window. Share the route from the door to the lift and identify the person who can open the entrance."
        ),
    ),
    "burnaby": (
        _("How do I describe a Burnaby move with a separate storage locker?"),
        _(
            "List the locker as a separate pickup point, even when it is in the same building. Include the floor, the path to the loading area and any items that need to come out first."
        ),
    ),
    "surrey": (
        _("Can I include a second pickup in Surrey?"),
        _(
            "Describe both stops and what needs to travel from each one. Confirm the order, access times and who will be there. Ask how the additional stop affects the estimate."
        ),
    ),
    "richmond": (
        _("What if the Richmond loading bay is shared with deliveries?"),
        _(
            "Ask the building contact when the bay is available and where the team can wait if it is occupied. Check whether the elevator reservation covers that same period."
        ),
    ),
    "coquitlam": (
        _("How should I plan a Coquitlam move between a house and a condo?"),
        _(
            "Compare the driveway or street approach at the house with the reserved entrance at the condo. Give the mover both routes and ask which furniture should be loaded last for easier unloading."
        ),
    ),
    "north-vancouver": (
        _("What if I cannot meet the team at both North Vancouver addresses?"),
        _(
            "Arrange a second contact for the destination and confirm who can accept delivery. Give them a room plan and agree on how to reach you if an item will not fit."
        ),
    ),
    "west-vancouver": (
        _("What should I measure before moving a sofa in West Vancouver?"),
        _(
            "Check the full width of the sofa, including the arms, and measure gates, steps and turns along the approach. Share photographs privately if requested and ask about handling before the move."
        ),
    ),
}


PLANNING_EXAMPLES = {
    "residential-moving": (
        _(
            "When you request an estimate, tell us whether the move includes a garage, a balcony or a storage locker. Ask about packing help and any furniture that needs to be taken apart before loading."
        ),
        _(
            "When you are moving locally, it can be tempting to leave the last few cupboards until the morning. Instead, choose a point when you will stop packing and start checking the rooms. Walk through the kitchen, bathroom and storage areas with the person who knows what is staying behind. A labelled shelf for keys and cleaning supplies helps prevent them from being packed by mistake."
        ),
        _(
            "For a move from a house to a smaller apartment, draw the new rooms before deciding which pieces to take. Include doors, windows and the space needed to open drawers. If a dining table will only fit with its extension removed, ask who will take it apart, how the leaves will travel and where they can be stored at the new address."
        ),
        _(
            "Once the vehicle is loaded, check the old home before handing back the keys. At the destination, confirm the placement of each large piece while the path is clear. A few minutes spent checking that you can open a wardrobe or reach a light switch can save you from moving a heavy item again after the room fills up."
        ),
    ),
    "commercial-moving": (
        _(
            "Keep the names of clients and other sensitive information off visible labels. Use an internal identifier for each container and keep the matching list with your own coordinator. At the new office, have that person check the delivered containers against the list before anyone starts unpacking. Agree in advance on who can open the room and receive the delivery."
        ),
        _(
            "A shared filing room needs a different plan from a row of desks. Assign a staff member to decide which records can move, which need secure handling and which should remain accessible throughout the relocation. Ask about the handling arrangements before including any files in the general inventory."
        ),
        _(
            "Consider a small office that receives deliveries throughout the day. Ask who will redirect incoming parcels while the reception desk is in transit. Put the new delivery instructions in the hands of the person managing suppliers, and decide when the old address should stop accepting deliveries. Keep a contact available for any shipment already on its way."
        ),
        _(
            "Before the move, give each team a simple version of the floor plan. Mark each workstation with a number and use that number on its chair, equipment carton and cable bag. Ask the person responsible for shared equipment to identify which items need to be ready first and which can wait until the desks are in place."
        ),
        _(
            "For a phased relocation, ask for a separate list of tasks for each visit. A second trip may involve another access window, a different contact and a smaller inventory. Confirm who will check each area before the team leaves. Have your own staff test phones, computers and shared systems before announcing that the office is ready to reopen."
        ),
    ),
    "long-distance-moving": (
        _(
            "For an extra stop, check whether you need to bring keys, reserve an elevator or arrange access with a third person. Include the stop in the itinerary even if you are collecting only one piece."
        ),
        _(
            "A change of province may also change the time you can be reached. Write the local time and time zone beside each access window, especially when you are coordinating with someone at the other end. Confirm the day as well as the hour. Keep one copy of the agreed schedule with the person travelling and another with the person receiving the load."
        ),
        _(
            "If the new address is still being finalized, give us the destination area and describe the kind of property you expect to move into. Tell us which details are provisional. Once you know the address, check the approach to the building and the distance from the loading point to the rooms. Ask for the estimate to be updated before you rely on it."
        ),
        _(
            "The person who receives your shipment may be seeing the new home for the first time. Give them a simple floor plan with the same room names used on your cartons. Mark which items need to be accessible immediately and where to put anything that will not fit through the intended doorway. Confirm how they can reach you during unloading."
        ),
        _(
            "For a move between British Columbia and Alberta, plan your own journey separately from the shipment. Keep essential documents, medication, chargers and a change of clothes with you. If your travel plans change, update the destination contact and ask how the change affects the delivery arrangements. Check the agreed contact procedure before leaving your old home."
        ),
        _(
            "If you are collecting belongings from two homes, label each group before pickup. A single inventory can show which address each item comes from and where it belongs. Record any pieces that will travel separately. At delivery, compare the items against the final list, note any discrepancies and follow the agreed procedure for reporting them."
        ),
    ),
    "packing-services": (
        _(
            "If you are packing some rooms yourself, agree on a clear handover. For example, you might finish the bedrooms and leave the dishes and framed pictures for the packing team. Label the boxes you have already closed. Keep the remaining items together and point out any pieces that need a separate assessment before packing."
        ),
        _(
            "For a kitchen, start with the serving dishes you use least often. Keep a small set of everyday items aside until the last meal. Ask how the team will protect the rims of glasses and separate heavy dishes from delicate pieces. If the original packaging is available, check that the inserts are intact and tell the team which items they fit."
        ),
    ),
    "storage-services": (
        _(
            "If you expect to need your winter clothes before the rest of the shipment, ask about access to individual cartons. Keep a list of the items going into storage and label each box on two sides. Agree on who can request a release, how much notice is needed and what a separate delivery would involve."
        ),
    ),
    "junk-removal": (
        _(
            "For a clear-out during a move, mark the pieces that must stay before anyone starts carrying items outside. Ask each person sharing the space to check the removal list. If a cabinet belongs to the property owner or a colleague, confirm permission before arranging pickup. Keep the removal list separate from the moving inventory."
        ),
    ),
    "specialty-moving": (
        _(
            "Ask whether the piece needs dedicated equipment or a separate visit before arranging the rest of the move."
        ),
        _(
            "Consider a display cabinet with glass shelves. Measure the cabinet with its doors closed and check whether the shelves can be removed safely. Ask how the glass should be protected and what the team needs to know about the frame. If the cabinet is fixed to a wall, confirm who will detach it and whether that work is included."
        ),
        _(
            "At the destination, mark the intended position and clear enough space for the piece to turn. Check the floor surface and any change in level along the route. If a narrow opening makes the plan uncertain, discuss the measurements before moving day and agree on an alternative position that leaves the room usable."
        ),
    ),
    "cities": (
        _(
            "Before packing, decide which parts of the move need extra help. You may want to box the bedrooms yourself and ask about packing the kitchen, or arrange a separate pickup for furniture that will not fit at the new address. Include these decisions in your estimate request and ask how they affect the schedule for each stop."
        ),
    ),
}
