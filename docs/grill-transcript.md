# Grill transcript: Hokie Food Swiper

Grill session run with the `grill-with-docs` skill, followed in the same session by the `to-prd` seam check. Copied word for word from the chat, from the student's pitch through approval of the test seams. Typos are left as typed. Notes in [square brackets] mark where the agent edited files.

Before the pitch, the student chose the idea: a Virginia Tech version of an existing "swipe on dining hall food" project (https://github.com/notnavv/Tinder-for-Food). No code from that project is used.

---

**Student:**

> I mean I feel like it is pretty straight forward no? Students have too many options on what to eat so now we can narrow it down on what to eat something like that

**Agent:**

I'll use that as your pitch, word for word, as line 1 of the transcript: *"Students have too many options on what to eat so now we can narrow it down on what to eat."*

Here's round 1 of the grill. Reply "yes" to accept a recommendation, or say what you'd do instead. Overrides are what get graded, so push back wherever you actually disagree.

---

❓ **Q1 - Core loop**: You said "narrow it down." Should it work like this? A student swipes through dishes one at a time, choosing **Like** or **Pass**. The app then shows their liked dishes as a shortlist, so the decision is "pick from these 5," not "pick from 200." The alternative is a quiz or filter flow ("I want something spicy, under 10 minutes away"), with no swiping.

➡️ Yes: a swipe deck of Like and Pass that builds a personal shortlist.

---

❓ **Q2 - What gets swiped**: When you say "options," do you mean **dishes** (Chicken Tikka Bowl) or **places** (Turner Place, D2)? Should a student swipe on dishes, with each dish belonging to exactly one dining location? Here's a scenario to test it: the same cheeseburger is sold at two places. Is that one dish, or two?

➡️ Yes: they swipe on dishes, and each dish belongs to one location. The cheeseburger at two places counts as two dishes. This gives the location → dishes one-to-many relationship.

---

❓ **Q3 - Who is the student**: Should the app skip passwords? A student would pick their name from a list, or create a profile, and the app would remember them for the session. Real login adds password hashing and sign-up validation, plus an extra issue or two, and none of that is graded. On the other hand, anyone could swipe as anyone else.

➡️ Yes: profiles without passwords. Students are a create/read/update/delete entity you pick from a list.

---

❓ **Q4 - Where the food data comes from**: Should the dish catalog be fixed and seeded by hand, with no daily menus and no breakfast, lunch or dinner periods? A dish is either offered or it isn't. The alternative is dated menus ("what's at Owens today"). That's more realistic, but it adds a menu table, date handling and much more seed data.

➡️ Yes: a fixed catalog in `seed.sql`, with no dates or meal periods.

---

❓ **Q5 - Which places count**: Should it cover only on-campus VT Dining Services locations, not off-campus restaurants on Main Street? That keeps the data small, and it means a meal swipe or dining dollars work everywhere in the app.

➡️ Yes: on-campus VT dining locations only.

---

Things that depend on these answers wait for the next rounds: what the shortlist ranks by, whether a student can re-swipe a dish, who can edit dishes and locations, and whether dishes get tags such as vegetarian.

**Housekeeping:** save this whole conversation as it happens. You'll paste it into `docs/grill-transcript.md` later, and the `to-prd` step has to run in this same session.

---

**Student:**

> Yes, Yes, Yes, Yes

**Agent:**

Four answers for five questions. I'm reading them as yes to Q1–Q4, with **Q5 (on-campus VT locations only) still open**. Tell me if I've lined them up wrong. First I'll record the settled terms in the glossary.

[Agent created `CONTEXT.md` with the terms Dish, Location, Student, Swipe, Shortlist and Catalog.]

I created `CONTEXT.md` with six terms: Dish, Location, Student, Swipe, Shortlist and Catalog. I used "VT Eats" as a placeholder app name. The name is your call, so rename it whenever you like.

**On grading:** you've accepted all four recommendations so far, and overrides are worth 25 points. Don't make up disagreements, but check each recommendation against how you'd actually use the app. Several in this round are real judgment calls.

---

❓ **Q5 - Which places count** *(still open)*: Should the app cover only on-campus VT Dining Services locations, not Main Street restaurants?

➡️ Yes: on-campus only.

---

❓ **Q6 - What the Shortlist shows**: Should the Shortlist group a Student's liked Dishes by Location, with the Location that has the most likes at the top? That way "go to Turner Place, you liked 4 things there" answers "where should I eat?" The alternative is a flat list, or a single random pick from the Shortlist ("decide for me").

➡️ Yes: grouped by Location, with the most-liked Location first.

---

❓ **Q7 - Swiping the same Dish twice**: Should each Student get at most one Swipe per Dish? The deck would show only Dishes they haven't swiped, and they could flip a Like to a Pass, or remove the Swipe, from their Shortlist page. A scenario to consider: a Student has swiped all 30 Dishes. When the deck runs out, should it say "you've seen everything" and offer to reset their Swipes?

➡️ Yes: one Swipe per Student per Dish, editable afterward, and a "you've seen everything" message with a reset button.

---

❓ **Q8 - Who can edit the Catalog**: There are no passwords, so should any Student be able to add, edit and delete Locations and Dishes, with no admin role? The cost: anyone could delete D2.

➡️ Yes: no admin role. Catalog editing is open to everyone.

---

❓ **Q9 - Dietary tags**: Should Dishes carry tags such as Vegetarian, Vegan, Gluten-free and Halal, and should a Student be able to filter the deck by them ("only show me vegetarian")? That adds a second many-to-many relationship, Dish ↔ Tag. The tags themselves would be seeded and not editable in the app.

➡️ Yes: seeded tags, a filter on the deck, and no CRUD screens for tags.

---

❓ **Q10 - What a Dish holds**: Should a Dish have a name, its Location, a price in dining dollars and a short description? Validation would reject a missing name, a negative price, or a name already used at the same Location. Leave out photos, because image uploads add work.

➡️ Yes: name, Location, price and description, with those three validation rules and no photos.

---

❓ **Q11 - Deleting things that have children**: Suppose someone deletes Owens while it still has 8 Dishes. Should the app **refuse**, with a message like "Remove Owens's Dishes first"? Deleting a Student or a Dish would quietly delete their Swipes along with them.

➡️ Yes: block deleting a Location that has Dishes. Deleting a Student or a Dish removes its Swipes.

---

**Student:**

> No, Yes, Yes, Yes, Yes, Yes, No
> [Request interrupted by user]
> Sorry

**Agent:**

No need to apologize. Here's how I've lined up your answers:

- **Q5 (on-campus only):** No, an override
- **Q6–Q10:** Yes
- **Q11 (block deleting a Location that has Dishes):** No, an override

The grader scores overrides on your reasoning, so I need two things before I record them. Answer in your own words, since this goes into the transcript and into `decisions.md`.

1. **Q5:** What should be included instead? Main Street restaurants, Downtown Blacksburg in general, or something else? And why? For example: "students eat off campus as much as in dining halls," or "dining hall food is too repetitive."
2. **Q11:** What should happen when someone deletes Owens while it still has 8 Dishes? Should the app delete the Dishes and their Swipes along with it, or something else? And why?

Once you answer, I'll update `CONTEXT.md` and start round 3.

---

**Student:**

> Main Street restaurants, Downtown Blacksburg in general, Do whatever is best

**Agent:**

Here's where things stand:

**Q5** is an override, but it's missing a reason. The rubric gives 5 points per override for the reason you chose differently, so add one sentence on why you want downtown included. Your own experience is fine, like "most of my friends eat on Main Street." There's also one gap to close: do you mean **on campus plus downtown**, or downtown **instead of** campus?

**Q11:** "Do whatever is best" hands the decision back to me, which isn't an override. I'll record it as accepting my recommendation: block deleting a Location that still has Dishes. That's fine. You still have Q5, and there's more to come. If you really do prefer something else, tell me.

I'm adding the Tag term from Q9 to the glossary now. I'll update Location once you confirm the Q5 scope.

[Agent added the term Tag to `CONTEXT.md`.]

**Round 3.** These questions don't depend on the Q5 scope, so we can settle them now.

---

❓ **Q12 - How a Swipe works on screen**: Should a Swipe be two plain buttons, **Like** and **Pass**? Each would submit a form, and the page would reload with the next Dish. The alternative is a Tinder-style card you drag left or right with JavaScript. It looks better in the video, but it's more code and more places for bugs.

➡️ Yes: two buttons, a form submit, and a page reload.

---

❓ **Q13 - What a Student profile holds**: Should a Student have only a display name? It would be required, 1 to 50 characters, and unique, so two people can't both be "Alex." Possible extras: class year, a VT email, or a home Location.

➡️ Yes: display name only, required, at most 50 characters, unique.

---

❓ **Q14 - Deck order**: Should the deck show a Student's unswiped Dishes in **random** order? The alternative is a fixed order, such as by Location or alphabetically. A fixed order means you swipe through all of D2 before you see anything else.

➡️ Yes: random order.

---

❓ **Q15 - Combining Tag filters**: A Student selects both **Vegetarian** and **Gluten-free**. Should the deck show only Dishes that carry **both** Tags? The alternative shows Dishes with **either** one. Dietary needs are usually constraints, and a gluten-free vegetarian doesn't want something that's only vegetarian.

➡️ Yes: show only Dishes with every selected Tag.

---

Also, from above: give your **Q5 reason**, and tell me whether you meant campus **plus** downtown or downtown **instead of** campus.

---

**Student:**

> Yes, Yes, Yes, Yes

**Agent:**

Q12–Q15 are settled: two buttons, display name only, random order, and filters that require every selected Tag.

**Q5 is still open**, and the rest of the grill depends on it. I can't finish without:
1. **Campus plus downtown, or downtown instead of campus?**
2. **One sentence on why.** Without a reason, this override probably earns nothing.

Meanwhile, here's the last round of questions that don't depend on Q5:

---

❓ **Q16 - App name**: Should the app be called **VT Eats**, the placeholder I put in `CONTEXT.md`? It goes in the page header, the README and the video. Anything without "Tinder" in it works.

➡️ Yes: VT Eats.

---

❓ **Q17 - Who is swiping right now**: Should the current Student be picked from a dropdown in the navigation bar and remembered for the browser session? Changing the dropdown switches to another Student's deck and Shortlist. Until someone picks a Student, the deck and Shortlist pages ask you to choose one.

➡️ Yes: a dropdown in the navigation bar, remembered for the session.

---

❓ **Q18 - How much demo data**: Should `seed.sql` hold about 8 Locations, about 40 Dishes, the 4 Tags, and 3 Students who already have some Swipes? Then the Shortlist page looks real the moment the app starts, which helps the video.

➡️ Yes: about 8 Locations, 40 Dishes, 4 Tags, and 3 Students with existing Swipes.

---

**Student:**

> No call it like Hokie Food Swiper. Yes. Yes

**Agent:**

[Agent renamed the glossary in `CONTEXT.md` to Hokie Food Swiper.]

I've renamed the glossary to **Hokie Food Swiper**, and Q17 and Q18 are settled.

The name change counts as an override. A grader may see a name as a weak one, though, and it also has no reason attached. Your strongest override so far is Q5, and it still needs two things:

1. **Campus plus downtown, or downtown instead of campus?**
2. **One sentence on why** you want downtown restaurants included.

Q5 is the last open question in this round. Two follow-up questions depend on your answer:
- **Price:** dining dollars only cover on-campus food, so prices would be in plain dollars.
- **Area filter:** whether Locations get an on-campus or downtown label you can filter the deck by.

Once you answer, I'll ask those two and we'll be close to the PRD.

---

**Student:**

> Campus plus downtown more variety. Price

**Agent:**

[Agent updated Location and the description in `CONTEXT.md` to cover campus and downtown Blacksburg.]

**Q5 is settled:** campus **plus** downtown, because it gives more variety. It's a valid override with a reason, and I've updated Location in the glossary to match.

Your answer ended with "Price," so I'm taking that as a nod to the price question, which is first below. This is the **final round**:

---

❓ **Q19 - What a price means**: Dining dollars don't work downtown. Should every Dish's price be in **plain US dollars**? It would be required, between $0.00 and $100.00, with two decimal places. The alternative is to drop prices entirely and save a field and its validation, but then the app loses "cheap eats" as a reason to choose a Dish.

➡️ Yes: a required price in US dollars, from $0.00 to $100.00.

---

❓ **Q20 - On campus vs downtown**: Should every Location carry an **Area**, either *On campus* or *Downtown*? The deck would then get an Area filter alongside the Tag filter, so a Student who isn't walking to Main Street tonight could choose "only on campus." Without it, the two kinds of Location look the same in the app.

➡️ Yes: a required Area on each Location, plus an Area filter on the deck.

---

After these two, every branch of the design tree has been visited. Tell me whether you agree we've reached a shared understanding. Once you do, I'll run `to-prd` in this same session and commit the raw PRD to `docs/prd.md` before anyone edits it.

---

**Student:**

> Yes, Yes

**Agent:**

[Agent added the term Area to `CONTEXT.md`.]

That covers all 20 questions, and I've added Area to the glossary. Here's everything we settled. Check it before I write the PRD.

**Hokie Food Swiper.** Your pitch: *"Students have too many options on what to eat so now we can narrow it down on what to eat."*

| # | Decision | |
|---|---|---|
| Q1 | Students swipe Like or Pass through a deck of Dishes, which builds their Shortlist | accepted |
| Q2 | They swipe Dishes, not Locations, and each Dish belongs to exactly one Location | accepted |
| Q3 | Students are profiles with no password, picked from a list | accepted |
| Q4 | The Catalog is fixed and seeded by hand, with no dates or meal periods | accepted |
| Q5 | Locations cover **campus plus downtown Blacksburg**, for "more variety" | **override** |
| Q6 | The Shortlist is grouped by Location, with the most-liked Location first | accepted |
| Q7 | One Swipe per Student per Dish, editable from the Shortlist; an empty deck shows "seen everything" and offers a reset | accepted |
| Q8 | There's no admin role, so anyone can edit the Catalog | accepted |
| Q9 | Tags are seeded (Vegetarian, Vegan, Gluten-free, Halal) and the deck can filter by them | accepted |
| Q10 | A Dish has a name, a Location, a price and a description. A name is required and must be unique within its Location. No photos | accepted |
| Q11 | Deleting a Location that has Dishes is blocked. Deleting a Student or a Dish removes its Swipes | accepted (deferred to me) |
| Q12 | Like and Pass are buttons that submit a form; there's no drag-to-swipe | accepted |
| Q13 | A Student is a display name only: required, at most 50 characters, unique | accepted |
| Q14 | The deck shows Dishes in random order | accepted |
| Q15 | Several Tag filters together show only Dishes with every selected Tag | accepted |
| Q16 | The app is named **Hokie Food Swiper** | **override** (no reason given) |
| Q17 | The current Student is chosen from a dropdown in the navigation bar and remembered for the session | accepted |
| Q18 | Seed data: about 8 Locations, 40 Dishes, 4 Tags and 3 Students who already have Swipes | accepted |
| Q19 | Prices are required, in US dollars, from $0 to $100 | accepted |
| Q20 | Each Location has an Area, On campus or Downtown, and the deck can filter by Area | accepted |

**About your grade:** you have one solid override (Q5) and one weak one (Q16, with no reason). If any accepted decision doesn't match how you'd really use the app, now is the time to change it. Once the PRD is generated, changes go into the PRD changelog instead. That changelog is also graded, so you'll get another chance there. Don't invent disagreements just for points.

Reply **"confirmed"**, or name any decision you want to change. If you add a reason to Q16, I'll record it. Once you confirm, I'll run `to-prd` and commit the raw PRD before anyone edits it.

---

**Student:**

> Confirmed

**Agent:**

The to-prd skill has a checkpoint: before writing, I have to agree the test seams with you. First I'll look at how the template is wired.

[Agent read the template's `app/__init__.py`, `run.py`, `requirements.txt`, `app/views.py` and `Dockerfile`.]

Before I write the PRD, the skill needs you to sign off on **where the tests attach**: the test seams.

**What I found in the template:** there are no tests yet. The app opens a single MySQL connection the moment it's imported, and the host, port, password and database name (`northwind`) are hard-coded. That means a test can't point the app at a separate test database without changing that code.

**The seams I'd use:**

1. **The HTTP seam, which is the main one.** Tests use Flask's built-in test client to submit forms and load pages the way a browser would. They then check the response (the page content and flash error messages) and what landed in the database. One test per behavior, for example:
   - "posting a Dish with a negative price shows an error and saves nothing"
   - "a second Swipe on the same Dish updates the first instead of duplicating it"
   - "the deck with Vegetarian + Gluten-free shows only Dishes with both Tags"
   - "deleting a Location that has Dishes is refused"
2. **A real MySQL test database, with no mocks.** Each test run loads `db/schema.sql` and `db/seed.sql` into a separate test database. This checks the foreign keys, unique constraints and cascades for real, which mocks would hide. The cost is that MySQL has to be running before you run the tests.
3. **A required change.** The database settings come from environment variables, with the current values as defaults. The app runs the same as before, and tests can point it at the test database.

I'm not proposing a lower seam that tests the query functions directly. The HTTP tests already cover them, and a second seam would double the test code for little gain.

Do these seams match what you expect? Reply **"yes"** and I'll write the PRD, or tell me what to change. One example: dropping the tests' MySQL requirement in favor of mocks, which is faster to run but checks less.

---

**Student:**

> yes

[Agent wrote `docs/prd.md` and committed it unedited, after committing `CONTEXT.md`.]

---

# Part 2: the pivot to student housing

After the food app was built, the student decided to pivot. Copied word for word from the chat, from the pivot decision through confirmation. Agent messages that only discussed options before the pivot are summarized in [square brackets].

[The student had asked about making the app feel more like a phone app, considered restarting with a poker trainer or the earlier Arrivals idea, and decided to keep the project. The agent recommended staying with food and doing a mobile-first redesign. The student then proposed apartments.]

**Student:**

> or like student housing instead of food. I think food is too generic let's pivot to this instead

**Agent:**

We'll pivot to student housing. Your reason, word for word, for `decisions.md` and the changelog: *"I think food is too generic."*

**To keep the paper trail honest, I'll do it this way:**
1. **A short new grill on housing**, starting now and recorded as a second part of `docs/grill-transcript.md`.
2. **A new PRD from `to-prd`**, committed raw, which you then edit and log in the changelog as before.
3. **New issues, then the build.** The current code converts well: Locations become complexes, Dishes become floor plans, Tags become amenities. Most of the work is renaming and reseeding, plus the mobile swipe redesign.

The old food PRD and issues stay in git history as part of the story.

**Housing grill, round 1.** Reply "yes" to accept a recommendation, and **give a reason with every "no."**

---

❓ **H1 - What gets swiped**: Should a Student swipe on **floor plans** ("2 bed / 2 bath at Foxridge, $650 per person") rather than whole complexes? Most Blacksburg leases are per bedroom, and the same complex often has a $550 plan and an $850 plan.

➡️ Yes: swipe floor plans, each belonging to one complex.

---

❓ **H2 - How rent is shown**: Should rent be **per person per month**, required, between $200 and $2,500? That's how students compare places. The alternative is the total for the unit, which favors smaller units.

➡️ Yes: per person per month, $200–$2,500.

---

❓ **H3 - Distance instead of Area**: The food app sorted places into On campus and Downtown. Should every complex instead get a **commute**: *Walk to campus*, *Bus route* or *Car needed*, with the deck filterable by it?

➡️ Yes: those three commute options, plus a filter.

---

❓ **H4 - Amenities**: Should Tags become seeded **amenities**: Pet-friendly, Furnished, Utilities included, In-unit laundry and Parking? A filter would show only plans that have every amenity selected, as with the food Tags.

➡️ Yes: those five amenities, with a filter that requires all selected ones.

---

❓ **H5 - Replace "Decide for me" with roommate matching**: A random pick makes sense for dinner, not for a 12-month lease. Should we cut it and add **"Match with a roommate"** instead? You'd pick another Student and see the floor plans you **both** Liked. That's the one feature only housing has, and it's the real Tinder idea: a mutual match.

➡️ Yes: cut Decide for me and add roommate matching.

---

❓ **H6 - Mobile-first swiping**: Should the app become **phone-first**, with a bottom tab bar and a card you **drag** right to Like and left to Pass, keeping the buttons as a fallback? In the food grill you chose plain buttons (Q12), so this would reverse that. You gave the reason earlier: the idea is "based off a swiping base phone mechanic."

➡️ Yes: phone-first, with drag-to-swipe.

---

Downstream questions wait for these answers: what the floor plan's description must cover, how the Shortlist is ordered, and the seed data (real complexes such as Foxridge, Terrace View, The Edge and Collegiate Suites, with approximate rents).

---

**Student:**

> Yes, Yes, Yes, Yes, yes, Yes, Yes, Yes

**Agent:**

That's 8 yeses for 6 questions, so I'm reading it as **yes to H1–H6**. I'll record it that way unless you tell me otherwise.

One honest note: that's six recommendations accepted with no overrides. You still have Q5 and Q16 from the food grill. If you see something below you'd really do differently, say so, with a reason.

**Housing grill, round 2:**

---

❓ **H7 - What a floor plan holds**: Should a floor plan have a **name** ("2x2 Classic"), its **complex**, **beds** (whole number, 1–6), **baths** (1–6, in half steps, so 2.5 is fine), **rent** per person, and a required **description** (what's included, lease length, anything notable)? The name would have to be unique within its complex.

➡️ Yes: those fields and rules.

---

❓ **H8 - Shortlist order**: For food, the Shortlist grouped Likes by Location, most-liked first. For housing, should it instead be **one list sorted by rent, cheapest first**, with each plan showing its complex and commute? Price is usually the first thing students compare.

➡️ Yes: a flat list, cheapest first.

---

❓ **H9 - What a complex holds**: Should a complex have a **name**, a **commute** (H3) and a **street address**, all required? The address lets a Student look it up on a map. The alternative is no address.

➡️ Yes: name, commute and address, all required.

---

❓ **H10 - Roommate match rules**: On "Match with a roommate," you pick any other Student and see the floor plans you've **both** Liked, cheapest first. If there are none, the page says so and points both of you to the deck. You can't match with yourself.

➡️ Yes: those rules.

---

❓ **H11 - Deleting**: Should deletes work the same as in the food version? Deleting a complex that still has floor plans is refused. Deleting a floor plan or a Student also removes their Swipes.

➡️ Yes: same rules as before.

---

❓ **H12 - Demo data**: Should the seed use about **8 real Blacksburg student complexes** spread across the three commute options, with about **30 floor plans** at approximate rents, labeled as demo data? The 3 Students would have Swipes, including some overlapping Likes so roommate matching has something to show.

➡️ Yes: real complex names, approximate rents, overlapping Likes.

---

If you agree with all of these, the grill is done. Confirm that we've reached a shared understanding, and I'll generate the new PRD.

---

**Student:**

> Yes, Yes, Yes, Yes, Yes, Yes

**Agent:**

All six accepted. One question is left that the pivot creates, and then a check that we're done:

---

❓ **H13 - App name**: "Hokie *Food* Swiper" no longer fits. Should it be **Hokie Housing Swiper**, which keeps the name you chose and swaps one word? You chose the original because it "sounds cooler," so this one is your call.

➡️ Yes: Hokie Housing Swiper.

---

[The agent then listed H1–H12 as settled, noted what carries over from the food grill (profiles without passwords, the current Student chosen in the navigation, one Swipe per plan with changes allowed, random deck order, the fixed Catalog, open editing, a reset that clears only Passes), asked for "confirmed" and an answer to H13, and updated the glossary in `CONTEXT.md` to the housing terms.]

---

**Student:**

> Yes Hokie House Swiper.

[Grill confirmed. H13 overridden: the app is named Hokie House Swiper.]
