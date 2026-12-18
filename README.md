# Japan, 12–26 May 2027

A day-by-day itinerary page: Tokyo, Hakone, Kanazawa, Kyoto, Nara, Koyasan, Osaka and Himeji.

The site is static: `index.html`, `photos/` and `map/`.

## Rebuild after editing

The page is generated from the files in `src/`:

- `src/app.js`: days, stops, trains
- `src/index.before.html`: header, checklist, budget, tips
- `src/scenes.js`: drawings
- `src/mapsvg.py`: the map

```bash
cp src/index.before.html index.html && python3 src/build.py
```

## Credits

- Photos: Wikimedia Commons contributors. Each photo is credited on the page with its licence and source link.
- Terrain: Geospatial Information Authority of Japan (GSI).
- Coastline: Natural Earth (public domain).
