# VTFC Match Pack Generator

Professional match-day PDF generator for **Verwood Town FC**.

Produces a 12-page tactical match pack including:

1. Cover page with badge, opponent, venue & match details
2. Line-up — 4-1-2-1-2 diamond formation diagram + full squad
3. Playing out shape — 3-2 build-up with Play / Bounce / Direct options
4. Match objectives — In & out of possession
5. Set piece roles & responsibilities + signal playbook
6. Corner Alpha — Near post attack (1 arm up)
7. Corner Beta — The Overload (2 arms up)
8. Corner Charlie — Short corner (ball bounced)
9. Corner Delta — The Train (2 arms low)
10. Defending corners — Hybrid zonal / man-to-man
11. Defending free kicks — Wide & deep
12. Must do's

## Usage

Edit the `MATCH_CONFIG`, `STARTING_XI`, and `SUBS` at the top of the script, then run:

```bash
python generate_match_pack.py
```

## Requirements

```
pip install reportlab pillow
```

## Brand Kit

- **Colours:** Red (#CC0000), White, Black (#1a1a1a), Gold (#C9A84C)
- **Badge:** Red shield, white diagonal stripes, black stag over football
- **Pillars:** Commitment • Work Rate • Accountability
- **Ground:** Potterne Park, Verwood, BH21 6RS
- **Founded:** 1905
- **League:** Dorset Premier League
