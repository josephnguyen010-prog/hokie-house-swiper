# PRD changelog

My edits to the AI-generated PRDs. The raw PRDs are in the commits named "Add raw ... PRD from to-prd skill (AI-generated, unedited)": [`64d227e`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/64d227e) (housing) and [`19a2152`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/19a2152) (food).

| PRD section | What I changed | Reason | Commit |
|---|---|---|---|
| Housing PRD, User Stories › Swiping the deck (stories 19a and 20) | Before: the deck could be filtered by Amenity and Commute only. After: a Student can set a maximum rent per person, and the deck only shows Floor plans at or under it. | because college students are broke and want to find the cheapeast option. | [`e53e2a5`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/e53e2a5) |
| Housing PRD, User Stories › Swiping the deck (stories 19b and 20) | Before: there was no way to filter by number of bedrooms. After: a Student can filter the deck to an exact number of bedrooms, from 1 to 6. | Gives them the joy of choice | [`e53e2a5`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/e53e2a5) |
| Housing PRD, User Stories › Swiping the deck (stories 21 to 23) and the app shell | Before: the deck showed how many Floor plans were left, and when you ran out it said "you've seen everything". After: the deck never shows a count. When you run out, a "More places on the way" card says to check back as new places are listed. | Because it keeps it simple and less overwhelming | [`ac643e6`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/ac643e6) |
| Food PRD, before the pivot ([`docs/archive/prd-food.md`](archive/prd-food.md)), stories 42a and 43 | Before: a Dish's description was optional. After: every Dish needs a description, and the form asks for allergens. | should be required for people with allergies. | [`1b400ab`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/1b400ab) |
