# Hokie House Swiper

A student housing picker for Virginia Tech students: a student swipes through floor plans at Blacksburg apartment complexes to narrow too many options down to a short list, and matches with roommates on the plans they both like.

## Language

**Complex**:
An apartment community in Blacksburg where Floor plans are leased, with a name, an address and a Commute.
_Avoid_: Location, building, property, apartment

**Commute**:
How a Student gets from a Complex to campus: Walk to campus, Bus route, or Car needed.
_Avoid_: Area, distance, zone

**Floor plan**:
One leasable layout at exactly one Complex, with beds, baths and a rent per person per month.
_Avoid_: Unit, listing, apartment, room

**Amenity**:
A feature a Floor plan offers, such as Pet-friendly, Furnished or Utilities included. A Floor plan can have several.
_Avoid_: Tag, feature, perk

**Student**:
A person who swipes on Floor plans, identified by a profile chosen from a list, with no password.
_Avoid_: User, account, tenant

**Swipe**:
A Student's verdict on one Floor plan: either Like or Pass.
_Avoid_: Rating, vote, review

**Shortlist**:
The Floor plans a Student has Liked, cheapest first.
_Avoid_: Favorites, saved, picks

**Roommate match**:
The Floor plans that two Students have both Liked.
_Avoid_: Mutual likes, overlap, pairing

**Catalog**:
The fixed set of Complexes and Floor plans, entered by hand.
_Avoid_: Listings, inventory
