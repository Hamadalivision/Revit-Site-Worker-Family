# ANSORI Site Worker: parameter schedule

Family `ANSORI_Site_Worker.rfa` (Revit 2025, Generic Model), release v04. 26 family parameters, all instance parameters, so every placed worker can have its own role.

| Parameter | Role | Default | Meaning | Geometric effect |
|---|---|---|---|---|
| EZ_Role | EZ, formula | worker | worker / guide / signal_person (scene_schema.md values) | None (data, follows Worker_Role) |
| Worker_Role | driving | 1 | 1 = general worker, 2 = guide (유도자), 3 = signal person (신호수) | Switches vest colour and print, helmet colour, arm pose, hand-held item, radio and whistle |
| Personal_Zone_Radius_Inner | formula | 0.57 | Inner radius of the ring = Personal_Zone_Radius - 30 mm | Ring band |
| EZ_ID | EZ, text | PER-01 | Person identifier in the scene (default PER-01) | None (data) |
| EZ_SignalMethodEstablished | EZ, formula | 0 | Yes for guide and signal person (Art. 40) | None (data, follows Worker_Role) |
| Role_General_Or_Guide | formula | 1 | Worker_Role is not 3 | Visibility of the relaxed left arm |
| Helmet_Is_Yellow | formula | 1 | General worker | Yellow helmet |
| EZ_Class | EZ, text | person | person | None (data) |
| Role_Is_Guide | formula | 0 | Worker_Role = 2 | Visibility of the orange vest, 유도자 prints, raised right arm with light baton |
| Personal_Zone_Radius | driving | 0.6 | Radius of the worker's personal zone ring at ground level (EZ_Envelope_Visual) | Resizes the ring |
| Role_Is_Signal | formula | 0 | Worker_Role = 3 | Visibility of the red vest, 신호수 prints, both signalling arms, flag, whistle and lanyard |
| Helmet_Is_White | formula | 0 | Guide or signal person | White helmet and belt radio |
| EZ_AssignedTo | EZ, text |  | Machine ID the guide or signal person is assigned to | None (data) |
| Role_Is_General | formula | 1 | Yes when Worker_Role is not 2 or 3 | Visibility of the yellow-green vest, ANSORI print, relaxed right arm |
| EZ_EyeHeight | EZ, length | 1.61 | Eye height above the feet: 1.61 m (eyes modelled at 1.612 m) | None (data) |

Material parameters (11, Materials and Finishes): GloveMaterial = WK_Glove_Grey, WorkwearMaterial = WK_Jacket_Navy, VestMaterial_Signal = WK_Vest_Red, HelmetMaterial_General = WK_Helmet_Yellow, HelmetMaterial_Guide_Signal = WK_Helmet_White, VestMaterial_Guide = WK_Vest_Orange, BootMaterial = WK_Boot_Leather, VestMaterial_General = WK_Vest_YellowGreen, ReflectiveMaterial = WK_Reflective_Silver, TrousersMaterial = WK_Trousers_Navy, SkinMaterial = WK_Skin.

The six EZ parameters are the shared parameters of `EZ_SharedParameters.txt`, so `export_scene.py` reads the worker exactly as it read EZ_Person (`EZ_Class = person`, `role`, `assigned_to`, `eye_height_m`, `signal_method_established`; `position` = the insertion point = the feet).
