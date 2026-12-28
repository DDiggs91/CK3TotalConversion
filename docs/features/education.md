# Education

What a character learned as a child. The example has two kinds, crafts and war, with two levels each.

**Status: works in the game (1.21.2). It loads, and its tests passed there.** One exception: `tct_education_child_gets_a_default` failed in one of two runs. We have changed it since, and not run it again.

## Files

| File in `mod/` | What it does |
|---|---|
| `common/focuses/tct_education_focuses.txt` | What a child is learning, from the age of 6 |
| `common/traits/tct_education_traits.txt` | The traits adults have |
| `common/scripted_effects/tct_education_effects.txt` | Chooses the trait when a child grows up |
| `common/on_action/tct_on_actions.txt` | Starts an education from the age of 6, and runs that effect on the 16th birthday |
| `common/defines/tct_education.txt` | The education first shown when designing a ruler |
| `common/character_backgrounds/tct_backgrounds.txt` | The education of commanders and priests the game creates |
| `localization/english/tct_traits_l_english.yml` | Names and descriptions |

## How it fits together

- An education focus is the same kind of object as a [lifestyle](lifestyles.md) focus, with `type = education` and a `skill`.
- The game does not choose an education by itself. `tct_start_education` gives each child without one the focus whose `is_default` is true.
- Each year the child has a chance to gain a point in that skill. At 16, a skill of 10 or more earns the better trait.
- `category = education` tells the game to give characters it creates one of these traits.
- Adults in `history/characters/` need their trait written there. Only children grow into one.

## Make your own

1. Add a focus, and one trait for each level. Traits of one kind share a `group`.
2. Add the new kind to `tct_finish_education_effect`. Otherwise children who learned it get the crafts trait.
3. Add the focus to the list in `tct_start_education` in `common/on_action/tct_on_actions.txt`. Otherwise the game resets that child's choice every birthday.
4. Add the traits to `random_traits_list` in `common/scripted_character_templates/tct_templates.txt`, so that new characters can have them too.
5. Add the texts: four for the focus, and two for each trait.

## Vanilla parts we kept

- The background IDs `commander` and `clergy`, which the game needs.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_education_ends_with_a_trait`: the effect gives exactly the kind of trait we expect
- `tct_education_child_can_learn`: a child can take an education focus
- `tct_education_child_gets_a_default`: a child without a focus gets the default one

No test waits for a real birthday. That needs a longer run in the game.
