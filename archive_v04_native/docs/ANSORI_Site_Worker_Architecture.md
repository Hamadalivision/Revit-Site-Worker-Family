# ANSORI Site Worker: family architecture

## One family, three roles
`ANSORI_Site_Worker.rfa` is a single Generic Model family with no nested families. All three roles are modelled in the same family; the instance parameter `Worker_Role` (1, 2, 3) drives yes/no formula parameters, and each solid's **Visible** parameter is associated with one of them:

| Visibility parameter | Formula | Controls |
|---|---|---|
| Role_Is_General | not(or(Worker_Role = 2, Worker_Role = 3)) | Yellow-green vest, ANSORI back print, relaxed right arm |
| Role_Is_Guide | Worker_Role = 2 | Orange vest, 유도자 prints, guiding right arm with light baton |
| Role_Is_Signal | Worker_Role = 3 | Red vest, 신호수 prints, raised flag arm, horizontal left arm, whistle and lanyard |
| Role_General_Or_Guide | not(Worker_Role = 3) | Relaxed left arm |
| Helmet_Is_Yellow / Helmet_Is_White | role 1 / roles 2 and 3 | Helmet colour (two helmet sets); belt radio follows the white helmet |

Any value other than 2 or 3 falls back to the general worker, so the family never shows an empty or doubled body.

## Body construction
All geometry is native Revit solids built by `wk_build.py` through the API: blends between ellipse or rounded-rectangle sections along any axis (body, limbs, clothing, boots), extrusions (brim, peak, bands, radio, flag), two revolutions (helmet domes) and model text (prints, Malgun Gothic). No imported meshes.

| Part | Construction |
|---|---|
| Boots | Rounded-rectangle blends, sole + upper + toe cap, laces at Fine |
| Legs and trousers | Ellipse blends from the ankle (0.19 m) to the hip (0.88 m), pockets at Fine |
| Torso and jacket | Rounded-rectangle blends 0.80-1.455 m, narrowing into the shoulders and neck |
| Vest | Blends 12 mm outside the jacket from 0.975 to 1.432 m, cut narrower at the top to open the armholes; two 50 mm reflective bands, braces, zip |
| Arms | Shoulder, upper arm, elbow, forearm, cuff, hand chained along each segment direction; one arm set per pose |
| Head | Neck, lower face and a half-ellipsoid cranium; nose, ears, eyes, brows and mouth at Medium/Fine |
| Helmet | Revolved dome (R 0.121 m, top at 1.815 m), brim and peak; chin straps at Fine |

## Level of detail
Coarse shows the body, clothing, vest with its reflective bands, helmet, baton and flag (81-82 elements). Medium adds the back prints, hair, nose, ears, eyes, thumbs, braces, belt buckle, radio, whistle and baton cap (99-101). Fine adds bootlaces, trouser pockets, brows, mouth, chin straps, zip, chest prints, lanyard and the radio antenna (119-125).

## Use in the C4 scene
- Insertion point = centre of the boot soles, so a scene `position` is the feet; `EZ_EyeHeight` is relative to that point.
- The six EZ shared parameters match `EZ_SharedParameters.txt`; `EZ_Role` and `EZ_SignalMethodEstablished` follow `Worker_Role` automatically. Set `EZ_ID` and `EZ_AssignedTo` per instance.
- `Personal_Zone_Radius` draws a ground ring on the `EZ_Envelope_Visual` subcategory (hide it with that subcategory).
- The worker faces -Y; rotate the instance to face the machine it guides.
