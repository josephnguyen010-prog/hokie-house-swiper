# 07 - Deck filters: Tags and Area

Status: open
Type: AFK
PRD stories: 19, 20, 21, 22, 23, 26

## What to build

The deck page gets a filter form: a checkbox per Tag and an Area choice (Any, On campus, Downtown). With several Tags selected, only Dishes carrying every selected Tag appear. Tag and Area filters combine. The filters live in the deck page's URL, so they survive each Like or Pass. When the filters match no unswiped Dishes but unswiped Dishes still exist, the deck says no Dishes match the filters instead of "you've seen everything."

## Acceptance criteria

- [ ] Filtering by one Tag shows only Dishes with that Tag.
- [ ] Filtering by several Tags shows only Dishes with all of them.
- [ ] Filtering by Area shows only Dishes at Locations in that Area.
- [ ] Tag and Area filters combine.
- [ ] Filters stay applied after a Like or Pass.
- [ ] Filters that match nothing unswiped show a "no Dishes match these filters" message.

## Blocked by

- #06
