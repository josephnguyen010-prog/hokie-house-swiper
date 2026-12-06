# PRD changelog

My edits to the AI-generated PRDs. Each entry links the commit that made the change. The raw PRDs are in the commits named "Add raw ... PRD from to-prd skill (AI-generated, unedited)".

## Housing PRD (`docs/prd.md`)

### 1. Added a maximum rent filter to the deck

- **Before:** the deck could be filtered by Amenity and Commute only.
- **After:** a Student can set a maximum rent per person, and the deck only shows Floor plans at or under it (stories 19a and 20).
- **Why:** because college students are broke and want to find the cheapeast option.
- **Commit:** `e53e2a5`

### 2. Added a bedroom filter to the deck

- **Before:** there was no way to filter by number of bedrooms.
- **After:** a Student can filter the deck to an exact number of bedrooms, from 1 to 6 (stories 19b and 20).
- **Why:** Gives them the joy of choice
- **Commit:** `e53e2a5`

### 3. Replaced "you've seen everything" with an endless deck

- **Before:** the deck showed how many Floor plans were left, and when you ran out it said "you've seen everything" (story 21).
- **After:** the deck never shows a count. When you run out, a "More places on the way" card says to check back as new places are listed (stories 21 to 23 and the app shell).
- **Why:** Because it keeps it simple and less overwhelming
- **Commit:** `ac643e6`

## Food PRD, before the pivot (`docs/archive/prd-food.md`)

### 4. Made the Dish description required

- **Before:** a Dish's description was optional.
- **After:** every Dish needs a description, and the form asks for allergens (stories 42a and 43).
- **Why:** should be required for people with allergies.
- **Commit:** `1b400ab`
