# Defects

Defects I caught in the agent's work, and how they were fixed.

## 1. Floor plans had no labels

- **What I caught:** The floor plans weren't labeled and just looked like squares
- **Fix:** the floor plans are now drawn like real ones, with walls, doors, windows and furniture, and every room is labelled (Bedroom, Bath, Living, Kitchen and so on).
- **Commit:** `5cd0510`

## 2. Filters pushed the page down

- **What I caught:** The filter moved everything down instead of being a dropdown
- **Fix:** the filters now open as a dropdown panel over the deck, so nothing else moves. Clicking outside it or pressing Escape closes it.
- **Commit:** `421e500`

## 3. Like and Pass buttons had no animation

- **What I caught:** The like and pass buttons didn't have any animation
- **Fix:** pressing Like or Pass now slides the card off the same way a drag does, and the next card slides in from the other side, like a carousel.
- **Commits:** `e218321`, then `e6e958c` (changed to a carousel)
