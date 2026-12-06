# Hokie House Swiper

A student housing picker for Virginia Tech students: a student swipes through floor plans at Blacksburg apartment complexes to narrow too many options down to a short list, and matches with roommates on the plans they both like.

## Language

**Complex**:
A place in Blacksburg where Floor plans are leased, with a name, an address, a Commute and a Home type: an apartment community, a townhouse community, or a street of rental houses or duplexes.
_Avoid_: Location, building, property, apartment

**Home type**:
What kind of place a Complex is: Apartment, Townhouse, House or Duplex.
_Avoid_: Category, kind, property type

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

**Likes**:
The Floor plans a Student has Liked, cheapest first. The same page has a Passed view for the plans they passed on.
_Avoid_: Shortlist (its old name), History, favorites, saved, picks

**Roommate match**:
The Floor plans that two Students have both Liked.
_Avoid_: Mutual likes, overlap, pairing

**House hunt**:
A group of Students looking for one place together. Each member's budget is private; the group's deck uses the lowest one.
_Avoid_: Team, party, household

**Catalog**:
The fixed set of Complexes and Floor plans, entered by hand.
_Avoid_: Listings, inventory
