# 05 - Dishes

Status: done
Type: AFK
PRD stories: 41, 42, 43, 44, 45, 46, 47, 48, 49

## What to build

A Dishes page listing every Dish with its Location, Area, price and Tags; pages to add and edit a Dish (name, Location, price, optional description, Tags as checkboxes); and a confirmed delete. Validation: the name is required; the price is required, numeric, between 0.00 and 100.00, with at most two decimal places; the name must not already exist at the same Location, though the same name at a different Location is fine. Errors keep every typed value. Deleting a Dish removes its Tag links and every Swipe on it.

## Acceptance criteria

- [x] The Dishes page lists every Dish with Location, Area, price (shown like $8.50) and Tags.
- [x] Adding a valid Dish saves it with its Tags.
- [x] Each invalid input (empty name, missing, non-numeric, negative, over-100 or three-decimal price, duplicate name at the same Location, missing Location) is rejected with its own message, and nothing is saved.
- [x] The same name at a different Location is accepted.
- [x] Editing applies the same validation, can move a Dish to another Location, and can change its Tags.
- [x] Deleting a Dish after confirmation removes it, its Tag links and its Swipes.

## Blocked by

- #04
