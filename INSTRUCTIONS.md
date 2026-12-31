<h1 align="center">Picture instructions</h1>

<p align="center">
  <a href="#what-you-need">What you need</a> &nbsp;|&nbsp;
  <a href="#1-make-the-files">1. Make</a> &nbsp;|&nbsp;
  <a href="#2-print-the-parts">2. Print</a> &nbsp;|&nbsp;
  <a href="#3-assemble-the-pieces">3. Assemble</a> &nbsp;|&nbsp;
  <a href="#4-display-your-hike">4. Display</a> &nbsp;|&nbsp;
  <a href="#fixes">Fixes</a> &nbsp;|&nbsp;
  <a href="README.md">Overview</a>
</p>

These instructions take one of your recorded hikes and turn it into a map on your wall. You will make the files on your
computer, print them, put the pieces together and hang them up.

There are 29 small steps, and you don't need any coding or CAD experience. Commands are ready to copy and paste. Most of
the wait is printing, about 7 hours per map, plus one night for glue to dry.

## What you need

<p align="center">
  <img src="images/guide/need.jpg" alt="A recorded hike as a GPX file, a 3D printer with a bed of 140 x 140 mm or larger, three filament colors (about 185 g per map), two 4x6 photo prints, simple tools (knife, photo cut guide, cutting mat, glue, wall strips, level), and a computer with Python 3.10 or newer" width="100%">
</p>

- **Hike:** one you recorded with Strava, AllTrails or a similar app
- **Printing:** a 3D printer and about 185 g of filament in three colors (PLA is a good choice)
- **Photos:** two 4x6 prints
- **Tools:** craft knife, cutting mat, super glue, removable wall strips and a level
- **Photo cut guide:** you print this yourself in step 18

## 1. Make the files

<img src="images/guide/01_export.jpg" width="100%" alt="Step 1. Export your hike. Click path: strava.com, Training > My Activities, Click your hike, ... menu, Export GPX">

**1. Export your hike.** On a computer, sign in at [strava.com](https://www.strava.com), open **Training > My Activities** and click your hike. On its page, click the **"..."** button, then **Export GPX** (the phone app can't do this).

**Using AllTrails?** Sign in at [alltrails.com](https://www.alltrails.com), click your profile, then **Activities**, and open your hike. Click **"..."**, then **Download route**, and pick GPX (*track* if it asks).

<br>

<img src="images/guide/02_rename.jpg" width="100%" alt="Step 2. Rename the file. Click path: Open Downloads, Right-click the GPX file, Rename, my_hike">

**2. Rename the file.** Open your Downloads folder, right-click the new GPX file and choose **Rename**. Call it `my_hike.gpx`, or just `my_hike` if your computer hides the `.gpx` ending.

<br>

<img src="images/guide/03_download.jpg" width="100%" alt="Step 3. Download this project. Click path: Open the project page, Green Code button, Download ZIP">

**3. Download this project.** Go to the [main project page](https://github.com/itsethanexplores/Adventure_Maps_Project) and find the green **Code** button just above the list of files. Click it, then click **Download ZIP** at the bottom of the little menu.

<br>

<img src="images/guide/04_unzip.jpg" width="100%" alt="Step 4. Unzip it. Click path: Open Downloads, Right-click the ZIP, Extract All">

**4. Unzip it.** In Downloads, right-click the ZIP and choose **Extract All** (on a Mac, double-click it). Open the new folder until you can see `make_models.py`; that is your project folder.

<br>

<img src="images/guide/05_place_gpx.jpg" width="100%" alt="Step 5. Add your hike. Click path: Drag my_hike.gpx, Drop it in the project folder">

**5. Add your hike.** Drag `my_hike.gpx` from Downloads into the project folder. It should sit right beside `make_models.py`, not inside another folder.

<br>

<img src="images/guide/06_python.jpg" width="100%" alt="Step 6. Install Python. Click path: python.org/downloads, Download button, Open the file, Install">

**6. Install Python.** Go to [python.org/downloads](https://www.python.org/downloads/) and click the download button near the top of the page. Open the file you get and follow the installer; if it offers to add Python to PATH, say yes.

<br>

<img src="images/guide/07_terminal.jpg" width="100%" alt="Step 7. Open a terminal. Click path: Open the project folder, Click the address bar, Type cmd, Press Enter">

**7. Open a terminal.** This is the window where you type commands. Open it from inside your project folder.

**Windows:** open the project folder, click the empty part of the address bar at the top, type `cmd` and press Enter.<br>
**Mac:** right-click the project folder in Finder, then choose **Services > New Terminal at Folder**.

<br>

<img src="images/guide/08_install.jpg" width="100%" alt="Step 8. Install the helpers. Click path: Copy the command, Paste it in the terminal, Press Enter">

**8. Install the helpers.** Copy this command, paste it into the terminal and press Enter. It downloads the packages the scripts use, and you only do it once.

```
python -m pip install -r requirements.txt
```

On a Mac, type `python3` instead of `python` here and in steps 9 and 10.

<br>

<img src="images/guide/09_build_map.jpg" width="100%" alt="Step 9. Build the map. Click path: Copy the command, Paste it in the terminal, Press Enter">

**9. Build the map.** Run this in the same terminal, and give it a minute. Three new files appear in a new `models` folder inside your project folder.

```
python make_models.py my_hike.gpx
```

<br>

<img src="images/guide/10_build_holder.jpg" width="100%" alt="Step 10. Build the holder. Click path: Change the words in quotes, Paste it in the terminal, Press Enter">

**10. Build the holder.** Put your own words between the quotes, then run it. The words are raised on the rim, and the holder lands in `models` too.

```
python make_holder.py --top "Trail Name" --bottom "Park or Date" --name my_hike --one-color
```

<br>

<img src="images/guide/11_preview.jpg" width="100%" alt="Step 11. Check the picture. Click path: Open the models folder, Open my_hike_preview.png">

**11. Check the picture.** Open the `models` folder and double-click `my_hike_preview.png`. The red line should look like the route you walked.

<br>

<img src="images/guide/12_slicer.jpg" width="100%" alt="Step 12. Load your slicer. Click path: Open your slicer, Drag in the STL files">

**12. Load your slicer.** Open the program you use for your 3D printer and drag in the STL files. Your own parts are in `models`, and the parts every map shares are in `stl`.

## 2. Print the parts

<img src="images/guide/13_fit_test.jpg" width="100%" alt="Step 13. Print the fit test. You need: fit_test_block.stl, fit_test_insert.stl">

**13. Print the fit test.** Print both fit test files from `stl` and find the tightest slot the small piece goes fully into. If it is the slot with 3 dots you are set; if not, see [Fixes](#fixes) before going on.

<br>

<img src="images/guide/14_settings.jpg" width="100%" alt="Step 14. Set up your prints. You need: 0.2 mm layers, Supports off, Do not rotate">

**14. Set up your prints.** Use 0.2 mm layers with supports turned off. Print every part the way it loads, without rotating it.

<br>

<img src="images/guide/15_print_terrain.jpg" width="100%" alt="Step 15. Print the terrain. You need: 1x terrain, Terrain color">

**15. Print the terrain.** Print one `my_hike_terrain_slotted.stl` in the color of the land you hiked. Add a brim if the corners lift off the bed.

<br>

<img src="images/guide/16_print_trail.jpg" width="100%" alt="Step 16. Print the trail. You need: 1x trail, Bright color">

**16. Print the trail.** Print one `my_hike_trail_insert.stl`. Pick a bright color so the route stands out.

<br>

<img src="images/guide/17_print_frames.jpg" width="100%" alt="Step 17. Print the frames. You need: 1x holder, 2x frame base, 2x frame top">

**17. Print the frames.** Print one holder from `models`, plus two frame bases and two frame tops from `stl`. Use the same frame color for all five.

<br>

<img src="images/guide/18_print_small.jpg" width="100%" alt="Step 18. Print the small parts. You need: 2x bow tie, 1x cut guide">

**18. Print the small parts.** Print two bow ties and one photo cut guide from `stl`, in any color. Joining more than one map takes [extra bow ties](#join-more-maps).

## 3. Assemble the pieces

Check that you have everything before you start. The small photos in these steps show a ten-map display, and one map goes
together the same way.

<p align="center">
  <img src="images/guide/pieces.jpg" alt="One map is 9 printed pieces and 2 photos: 1 terrain, 1 trail, 1 holder, 2 bow ties, 2 frame bases, 2 frame tops, 2 photos" width="100%">
</p>

<img src="images/guide/19_place_guide.jpg" width="100%" alt="Step 19. Line up the photo. You need: 4x6 photo, Cut guide, Cutting mat">

**19. Line up the photo.** Lay a photo on the cutting mat and set the cut guide on top. Slide it around until you like the view through the opening.

<br>

<img src="images/guide/20_cut_photo.jpg" width="100%" alt="Step 20. Cut the photo. You need: Craft knife, Do this twice">

**20. Cut the photo.** Hold the guide down by its raised rim and cut around the outside edge. Several light passes work better than one hard one; then do your second photo.

<br>

<img src="images/guide/21_press_trail.jpg" width="100%" alt="Step 21. Press in the trail. You need: 1x terrain, 1x trail">

**21. Press in the trail.** Line the trail piece up with the slot in the terrain. Press it down from one end to the other.

<br>

<img src="images/guide/22_bow_ties.jpg" width="100%" alt="Step 22. Join the bases. You need: 1x holder, 2x frame base, 2x bow tie">

**22. Join the bases.** Lay the holder face down, with one frame base above it and one below. Press a bow tie into the recess across each joint.

<br>

<img src="images/guide/23_glue.jpg" width="100%" alt="Step 23. Glue the back. You need: Super glue, Dry overnight">

**23. Glue the back.** Run a little super glue along the seams and over the bow ties. Leave everything flat overnight.

<br>

<img src="images/guide/24_connect.jpg" width="100%" alt="Step 24. Connect the panels (optional). You need: 2 or more glued panels, 5x bow tie per seam, Super glue">

**24. Connect the panels (optional).** Only for two or more maps; with one map, skip to step 25. Lay your glued panels face down, shift every other one by half a hexagon, and slide them together. Press 5 bow ties across each new seam, then glue it the same way as step 23.

<br>

<img src="images/guide/25_photos.jpg" width="100%" alt="Step 25. Drop in the photos. You need: 2x cut photo">

**25. Drop in the photos.** Turn the whole thing over. Lay a cut photo in each frame base, inside the raised ridge.

<br>

<img src="images/guide/26_frame_tops.jpg" width="100%" alt="Step 26. Add the frame tops. You need: 2x frame top, Super glue">

**26. Add the frame tops.** Put two small dots of glue on each frame base, outside the photo. Press a frame top onto each one.

<br>

<img src="images/guide/27_press_map.jpg" width="100%" alt="Step 27. Press in the map. You need: Your map, No glue">

**27. Press in the map.** Push the terrain down into the holder; it stays without glue. It fits six ways, so pick the one you like.

## 4. Display your hike

<img src="images/guide/28_strips.jpg" width="100%" alt="Step 28. Add wall strips. You need: Removable strips">

**28. Add wall strips.** Turn it over one more time. Stick removable strips on the back of the top and bottom hexagons.

<br>

<img src="images/guide/29_hang.jpg" width="100%" alt="Step 29. Hang it up. You need: Level, A clear wall">

**29. Hang it up.** Hold it on the wall and check it with a level. Press firmly over each strip, then step back and enjoy your hike.

## Join more maps

<p align="center">
  <img src="images/guide/more_maps.jpg" alt="Maps side by side, each one shifted half a hexagon. 1 map uses 2 bow ties, 2 maps use 9, 3 maps use 16. A dot marks each bow tie." width="100%">
</p>

Each dot is one bow tie. Every extra map takes 7 more: 2 to build its panel in step 22, and 5 to connect it in step 24.

**An alternative for larger panels:** half bow ties (`stl/bowtie_half.stl`) worked for me there. They go in the same spots as
the full ones but are thinner, so they have more wiggle room.

Build the maps together in step 9 so they share one scale:

```
python make_models.py hike1.gpx hike2.gpx
```

## Fixes

| Problem | What to do |
|---|---|
| Trail is too tight or too loose | Find your best slot in the fit test: 1 dot = 0.15, 2 = 0.13, 3 = 0.11, 4 = 0.10. Set `clearance` near the top of `make_models.py` to that number and build again |
| "No track points found" | Export the recorded activity, not a planned route |
| A gentle walk looks like mountains | Add `--max-stretch 3` |
| `python` is not recognized | Try `py` on Windows or `python3` on Mac and Linux |
| Tile will not go into the holder | Build the holder again with `--clearance 0.15` |

<details>
<summary><b>More options</b></summary>
<br>

| Add to `make_models.py` | Result |
|---|---|
| `--message "First line\|Second line"` | Hidden message on the underside |
| `--trail-width 2.4` | Wider trail |
| `--max-stretch 3` | Limits how much the height is exaggerated |
| `--rect --size 150` | Rectangular map instead of a hexagon. Does not fit the holder |
| `--no-slot` | Trail as a raised piece instead of a press-in one |

Leave `--one-color` off `make_holder.py` to get the rim text as its own file for a second color.

</details>

<details>
<summary><b>What each file does</b></summary>
<br>

| File | Purpose |
|---|---|
| `make_models.py` | GPX file to terrain, trail and preview picture |
| `make_holder.py` | Holder with your text, the bow tie, and the thinner half bow tie |
| `make_frame.py` | Rebuilds the photo frame |
| `make_cut_guide.py` | Rebuilds the photo cut guide |
| `fit_test.py` | Rebuilds the fit test |
| `stl/` | Ready-to-print parts that are the same for every map |
| `example/` | Sample hike and its ready-to-print files |

</details>
