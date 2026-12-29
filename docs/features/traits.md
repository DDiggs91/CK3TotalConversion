# Traits

Qualities of a character. Education traits have [their own page](education.md). The example has a pair of opposite personality traits, one that children can inherit, and one that grows with experience.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/traits/tct_traits.txt` | The four traits |
| `localization/english/tct_traits_l_english.yml` | Names and descriptions |

## How it fits together

- Text keys are `trait_<id>` and `trait_<id>_desc`. A trait that gains experience also needs `trait_track_<track>`.
- `icon` is a file in `gfx/interface/icons/traits/`. We reuse vanilla's pictures. A track's icon is `gfx/interface/icons/trait_level_tracks/<track>.dds`, which is why ours is called `travel`.
- Traits marked `category = personality` are given to generated characters. `RANDOM_PERSONALITY_TRAITS_BASE` in `common/defines/tct_people.txt` says how many. Raise it when you add more.
- Children born in the game get nothing by themselves. `tct_find_personality` in `common/on_action/tct_on_actions.txt` gives them a personality from the age of 8.
- `ai_boldness` and similar settings change how the AI behaves.
- The tenet `tct_tenet_courage` and both religions use these traits as virtues and sins.

## Make your own

1. Copy the trait closest to what you want.
2. Add its two text entries.
3. Give it out: in `history/characters/`, or with `add_trait` in an event or decision.
4. For a personality trait, also add it to `tct_find_personality` in `common/on_action/tct_on_actions.txt`. Otherwise no child born in the game will have it.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_traits_brave_adds_and_removes`: a trait can be given to a character
- `tct_traits_traveler_gains_experience`: a trait can gain experience
