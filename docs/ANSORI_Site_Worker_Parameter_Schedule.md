# ANSORI Site Worker: parameter schedule

Family `ANSORI_Site_Worker.rfa` (Revit 2025, Generic Model), release v09. All parameters are instance parameters, so every placed worker has its own role and EZ data.

| Parameter | Kind | Default | Meaning | Effect |
|---|---|---|---|---|
| Personal_Zone_Radius | driving | 0.6 | Radius of the personal-zone ring at ground level (EZ_Envelope_Visual) | Resizes the ring |
| Worker_Role | driving | 1 | 1 = general worker, 2 = guide (유도자), 3 = signal person (신호수) | Shows the matching worker (one nested mesh family per role) |
| EZ_EyeHeight | EZ, length | 1.63 | Eye height above the feet | None (data) |
| EZ_SignalMethodEstablished | EZ, formula | 0 | Yes for guide and signal person | None (follows Worker_Role) |
| Personal_Zone_Radius_Inner | formula | 0.57 | Personal_Zone_Radius - 30 mm | Ring band |
| EZ_AssignedTo | EZ, text |  | Machine the guide or signal person is assigned to | None (data) |
| EZ_Class | EZ, text | person | person | None (data) |
| EZ_ID | EZ, text | PER-01 | Person identifier in the scene (default PER-01) | None (data) |
| EZ_Role | EZ, formula | worker | worker / guide / signal_person (scene_schema.md values) | None (follows Worker_Role) |
| Role_Is_General | formula | 1 | Yes unless Worker_Role is 2 or 3 | Visibility of the general worker |
| Role_Is_Guide | formula | 0 | Worker_Role = 2 | Visibility of the guide |
| Role_Is_Signal | formula | 0 | Worker_Role = 3 | Visibility of the signal person |

The six EZ parameters are the shared parameters of `EZ_SharedParameters.txt`, so `export_scene.py` reads this family like EZ_Person: `EZ_Class = person`, `role`, `assigned_to`, `eye_height_m`, `signal_method_established`, and `position` = the insertion point = the feet.
