# 04 - Locations

Status: done
Type: AFK
PRD stories: 34, 35, 36, 37, 38, 39, 40

## What to build

A Locations page listing every Location with its Area and number of Dishes; a page per Location listing its Dishes; pages to add and edit a Location (name and Area); and a confirmed delete. A missing name or Area is rejected with a clear message. Deleting a Location that still has Dishes is refused with a message telling the user to remove its Dishes first.

## Acceptance criteria

- [x] The Locations page lists each Location with its Area and Dish count.
- [x] A Location's page lists its Dishes.
- [x] Adding and editing validate that the name is present (at most 100 characters) and the Area is On campus or Downtown; failures show a message and keep the typed values.
- [x] Deleting a Location with no Dishes works after confirmation.
- [x] Deleting a Location that has Dishes is refused with a message, and nothing is deleted.

## Blocked by

- #01
