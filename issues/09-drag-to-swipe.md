# 09 - Drag to swipe

Status: done
Type: AFK
PRD stories: 13, 14, 15

## What to build

The deck card can be dragged with touch or mouse. It follows the pointer, tilts, and shows a Like or Pass hint; released past about a third of its width it flies off and submits the same Like or Pass form the buttons use; otherwise it snaps back. Reduced-motion users get no fly-off animation. The buttons stay.

## Acceptance criteria

- [x] Dragging right past the threshold records a Like; left records a Pass.
- [x] A short drag snaps back and records nothing.
- [x] The card tilts and shows the hint while dragging.
- [x] Buttons still work, and the deck works with scripts disabled.
- [x] Checked in a real browser at phone width.

## Blocked by

- #08
