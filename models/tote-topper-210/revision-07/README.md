# Tote Topper 210 - Revision 07

The post prints on its side on the U1. The 110 mm foot and 25 mm tall pyramid assembly print upright. The installed rim seat stays at 210 mm. The plate is the same revision 05 geometry with the user-confirmed rim fit, and the top 10 mm of the post matches revision 06.

## Parts and printing

| File | Use |
| --- | --- |
| [02A post top fit test](02A-post-top-fit-test-side.3mf) | Check the revision 06 key geometry in the new side-print orientation against an existing plate. |
| [02B bottom joint and cardboard test](02B-post-bottom-and-card-test-side.3mf) | Test the base plug and the four card grooves in the same orientation as the full post. |
| [02C base socket fit test](02C-base-socket-fit-test.3mf) | Small section of the actual base. Test it with 02B and one pin. |
| [03A side-print post](03A-post-side-U1.3mf) | One full post. The 199.7 mm part lies along the U1 bed. Keep the delivered orientation. |
| [03B upright base](03B-base-upright.3mf) | One foot and pyramid, flat foot down. |
| [03C lock pin](03C-lock-pin.3mf) | One pin, flat bed face down. Use a short scrap of 1.75 mm filament as the keeper. |
| [01 plate](01-corner-fit-saddle.3mf) | Same geometry as the plates you already printed. |

The post, including both test cuts, rests on a long chamfer. A brim helps hold that narrow first-layer strip. The groove walls lie at 45 degrees in this print orientation. In the U1 diagnostic slice, normal auto support with On build plate only and a 25° threshold kept supports at the raised mating ends. The diagnostic uses a 5 mm outer brim. The 35° threshold added material along the grooves. Inspect the support and interface paths in Preview, then remove support and burrs before judging the fit. Use the same support setup for the tests and full post. The upright base has a diamond passage for the pin and the pin's keeper hole prints vertically. Use the calibrated PETG profile. The 3MFs contain model geometry.

## Base joint

Seat the 24.30 mm plug in the 24.50 mm base socket. The nominal gap is 0.10 mm per face, including diagonals. The plug engages 14.7 mm in the 15 mm socket. A shoulder takes the downward load. Rotate the post in 90-degree steps as needed so the pin passages line up. Choose the accessible side of the foot for the pin head before positioning the assembly behind the printer. Push the transverse pin through both parts. Insert a short piece of 1.75 mm filament through its exposed 2.1 mm hole and bend the ends so it stays in place. Remove the keeper first to disassemble. The pin takes lift loads across the joint. Test seating, removal and pin fit on the small pieces before committing to a full post.

## Cardboard panels

Each face has a 3.5 mm opening and 6 mm of straight capture depth. The raised post tapers away at the top so panels can feed down from above with the tote lifted off. Try a scrap of your actual box in 02B. Corrugated board thickness varies. Use clean, straight edges and avoid crushed or doubled flaps in the channel. With the feet placed, measure the clear face-to-face gap and start with about 10 mm extra panel width for 5 mm engagement on each side. Trim to the assembled spacing and leave ventilation and cable clearance. Treat panels as draft screens. Four separate feet still need a bench test with the empty tote before placing the assembly over the Mini.

## Next prints

1. Finish the revision 06 key test and the two planned plates.
2. Print 02B, 02C and one 03C pin on the U1. Try the assembled plug, pin, keeper and a piece of cardboard.
3. Print 02A on the U1 and compare its plate fit with the upright revision 06 test.
4. If those pass, print one full 03A and one 03B. Check shoulder seating, pin access and stance.
5. Print the other three sets and test the empty tote on an empty table. Confirm full bed travel and PTFE/cable loop clearance before use.
6. Cut the draft panels to the spacing of the assembled posts.

Run the generator and `check_geometry.py` from this directory with Python 3.12 and the pinned dependencies in `requirements.txt`. The [assembly STEP](tote-topper-210-assembly.step) is in installed orientation. [Digital results](QA.txt) cover the check geometry and printer diagnostics. Base fit, cardboard fit, pin retention, load and tip resistance still need physical testing.
