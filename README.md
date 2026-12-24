# Bahr House | بيت بحر

Walk through a seaside house before it is built. Move the sun across the day, change the floors, walls, fabrics and kitchen, then book a viewing.

**Walk in: https://rhazem13.github.io/bahr-house/**

بيت على الساحل الشمالي تتمشى فيه قبل ما يتبني: حرّك الشمس، وغيّر الأرضية والجدران والقماش وخشب المطبخ، واحجز معاينة.

This is my own project. The house is imagined, and the booking card is a demo that sends nothing. It runs in the browser, on phones and desktops, in Arabic and English.

## How it is made

- The house is modelled by Python scripts and rendered in Blender Cycles (`blender/`). Each room is rendered as separate layers of light: the sky, several positions of the sun, and the lamps.
- The browser mixes those layers live with a small WebGL engine written for this project (`web/src/engine.ts`), so the light follows the hour you choose and a new material shows at once.
- A light 3D model of the house carries the pictures while you walk from one room to the next.
- The floor textures are generated with numpy, and the sound of the sea is made in code with the Web Audio API. There are no stock photos, models or recordings.

## Run it

```bash
npm ci
npm run dev
npm run build    # static files in dist/
npm start        # serves dist/ on http://127.0.0.1:4862
```

The finished pictures are in `web/public/a`, so Blender is not needed to run the site. To render them again you need Blender 5.2 as a Python module; the paths at the top of the scripts are the ones on my computer.

## Credits

Fonts: Alexandria and Aref Ruqaa, under the SIL Open Font License 1.1.

Code, design, renders and sound © 2026 Hazem Ragab.
