# Trade

Goods made in one market can meet needs in another. The example has two goods, and two buildings that each need what the other makes. When a trade route joins their markets, both pay more tax.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## How trade works

- Each duchy is one **market**. It adds up what its buildings make and need.
- What is left after the market's own needs is a **surplus**.
- A **trade route** takes a surplus from one market to meet a need in another. There are three kinds:

| Route | Who can create it | What it does | In the example |
|---|---|---|---|
| Distribution | Dukes and above, inside their own realm | Meets needs. Earns no gold itself, and carries only basic goods. | Yes |
| Profit | Merchants and republics | Buys and sells goods for gold | No |
| Commission | A landed ruler, who pays a merchant | Meets needs for a few years | No |

## Files

| File in `mod/` | What it does |
|---|---|
| `common/trade/trade_good_types/tct_trade_goods.txt` | The two goods, wood and textiles, and their prices |
| `common/trade/trade_good_categories/tct_trade_good_categories.txt` | The group they belong to |
| `common/trade/county_potential_trade_goods/tct_county_potential_trade_goods.txt` | Which counties can make them |
| `common/districts/tct_trade_districts.txt` | A district for each good |
| `common/buildings/tct_trade_buildings.txt` | The buildings that make and need the goods |
| `history/provinces/tct_provinces.txt` | Builds both districts at the start |
| `common/roads/road_types/tct_roads.txt` | The road between the two markets |
| `common/modifiers/tct_trade_good_prices.txt` | Four price modifiers for each good, which the game's code uses |
| `common/trade/trade_market_toll_levels/tct_toll_levels.txt`, `common/defines/tct_trade.txt` | One toll level, which takes nothing |
| `common/trade_tasks/tct_trade_tasks.txt` | One task for traders, which nobody uses yet |
| `common/trade_goods_graphics/00_trade_goods_graphics.txt` | The models that stand near producers |
| `localization/english/tct_trade_l_english.yml` | Names and descriptions |

## How it fits together

- Pine 1 makes wood and needs textiles. Harbour 1 makes textiles and needs wood. Pine is in the Highlands and Harbour is on the North Coast, so they are in different markets.
- The King of the North can join them, because one is in their own land and the other belongs to their vassal.
- Governments allow distribution routes unless `distribution_trade_routes = no`. Ours says nothing, so it allows them.
- `is_basic = yes` lets a distribution route carry a good. Without it, nothing moves.
- `trade_good_need` in a building sets what it needs, and what it gains while the need is met. Here that is 1 commerce tax a month, before other bonuses.
- The road joins the capitals of the two duchies, Frost 1 and Harbour 1. The game refuses a route between markets that no road connects.
- Prices only matter to profit and commission routes, so they have no effect here yet.

## See it in the game

1. Start as the King of the North and open the trade window.
2. Create a distribution route between the Highlands and the North Coast. You can also turn on "Automate Routes" there.
3. Let a month pass. The Wood Yard's need should be met, and its tax should rise. Your vassal gains the same in Harbour.

A king run by the AI checks for new routes every six months.

## Make your own

1. Add the good, and put it in a group. If your goods should also be sold for gold, set prices that suit that.
2. List the counties that can make it.
3. Add a building that makes it, with `<good>_production_add`. Add a district for the building.
4. Add a `trade_good_need` for it to a building in another duchy of the same realm.
5. Add a road between the two duchies' capitals, if there is none. Each province in the list must touch the next.
6. Add its four price modifiers.
7. Unless you reuse a vanilla ID, also add:
   - icons at `gfx/interface/icons/trade/trade_goods/<good>.dds` and `<good>_small.dds`
   - number formats in `common/modifier_definition_formats/` for its production and price modifiers
   - text for the good and for each of those modifiers

## Vanilla parts we kept or removed

- **The goods have vanilla IDs,** because the game finds a good's icon by its ID. That also lets us use vanilla's texts and number formats.
- `trade_goods_graphics` replaces vanilla's file, which names goods that are gone. The game's code looks up its `default` entry.
- `merchant_government` is still an empty stub in `common/governments/tct_code_needs.txt`, and nobody can have it. Distribution routes don't need merchants.
- `trade_route_edited_summary_effect` is an empty stub in `common/scripted_effects/tct_code_needs.txt`.

## What is missing

- **Merchants, profit routes and commission routes.** Vanilla's merchant government also uses a company domicile, a kind of house unity and titles without land. Each would need its own example.
- **Tolls, monopolies, trade posts, entrepôts, trade leagues and trade expertise.** All of them build on merchants or republics.
- **Bartering.** It is a separate system with its own government rule.
- **The other two kingdoms.** They have no producers and no trade road.
- **The road's shape.** Vanilla's shapes don't fit our map, so the road may not be drawn, and the game may log "Could not find spline network strip". `vanilla/game/common/roads/road_types/_road_types.info` explains how to make shapes.

## Test

These are in `mod/tests/tct_trade_tests.txt`.

- `tct_trade_goods_are_on_the_map`: the two counties can make their goods
- `tct_trade_districts_produce_goods`: both districts were built, and they make something
- `tct_trade_counties_are_in_two_markets`: the two producers are in different markets
- `tct_trade_king_may_create_routes`: the king may create a distribution route

None of them checks that goods move. We found no effect in vanilla's script that creates a distribution route, so a test cannot make one. Check that by hand, with the steps above.
