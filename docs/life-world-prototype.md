# Life World — experience prototype

Related: #10, #11. This is a pre-W02 UX experiment, not a Three.js implementation or a new health system.

## Try
Run `python scripts/build_site.py --output _site` into a new/empty directory and open `_site/world/index.html` or serve `_site` locally. PR Actions uploads a preview artifact; it is not a production deployment.

Switch Private/Public, select a pace, and expand a cultural tile. The public tiles come from the existing validated Pingtung registry with their actual status. They are schematic and do not show coordinates, visits, guild membership, XP or ownership.

No raw health data, account registration, scripts, external dependencies, storage, location requests, analytics or form submission are added. Browser radio choices are ephemeral UI state, not a private authenticated vault. No live synchronization is claimed.

## Evidence
Three focused Python tests passed locally on the extracted renderer with fixture inputs (standalone import); full repository validation and exact-head CI must be checked separately. Browser/device testing is still pending. Network DNS prevents a full clone in the author environment.

## Next decision
Ask players whether they want a real 3D scene after trying the interaction. If yes, evaluate pinned Three.js, evidence-linked world JSON, accessibility and mobile rendering in W02/W03. Do not connect Apple Health to the public site. Private health research belongs in a separate user-controlled environment.
