<h1 align="center">Adventure Map Project</h1>

<p align="center">
  <b>Turn your own hike into a 3D-printed trail map for your wall.</b><br>
  Real terrain, your exact route, and two photos from the day.
</p>

<p align="center">
  <img src="images/guide/hero.jpg" alt="Finished wall display: ten 3D-printed trail maps in a row, with framed trip photos above and below" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-636944?labelColor=484744" alt="MIT license">
  <img src="https://img.shields.io/badge/python-3.10+-c86249?labelColor=484744" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/CAD_skills-none_needed-636944?labelColor=484744" alt="No CAD skills needed">
</p>

## How it works

<p align="center">
  <img src="images/guide/stages.jpg" alt="Four stages: make the files from your GPX track, print the parts, assemble the pieces, display your hike" width="100%">
</p>

You bring a recorded hike. The scripts here turn it into files you can print, and the parts press and lock together.

<p align="center">
  <a href="INSTRUCTIONS.md"><img src="images/guide/button.jpg" alt="Open the picture instructions" width="100%"></a>
</p>

## What you need

<p align="center">
  <img src="images/guide/need.jpg" alt="A recorded hike as a GPX file, a 3D printer with a bed of 140 x 140 mm or larger, three filament colors (about 185 g per map), two 4x6 photo prints, simple tools (knife, photo cut guide, cutting mat, glue, wall strips, level), and a computer with Python 3.10 or newer" width="100%">
</p>

The tools are a craft knife, a cutting mat, super glue, removable wall strips and a level. You print the photo cut guide
yourself. PLA is a good filament choice. Expect roughly 7 hours of printing per map.

## What you make

<p align="center">
  <img src="images/guide/pieces.jpg" alt="One map is 9 printed pieces and 2 photos: 1 terrain, 1 trail, 1 holder, 2 bow ties, 2 frame bases, 2 frame tops, 2 photos" width="100%">
</p>

<p align="center">
  <img src="images/guide/finished_map.jpg" alt="One finished map: a framed trip photo on top, the 3D-printed Grand Canyon trail map in the middle, and a second photo below. 5.2 inches wide and 13.5 inches tall" width="100%">
</p>

**No hike recorded yet?** Print the finished Grand Canyon map in `example/print` with the parts in `stl`, and start at
[step 13](INSTRUCTIONS.md#2-print-the-parts).

Free to use, change and share under the [MIT license](LICENSE). Elevation data [credits](CREDITS.md).

## Let an AI help

You can do everything above by hand, but you don't have to do it alone. An AI assistant can walk you through each step,
explain an error, or change the design for you. Every script here starts with a plain description of what it does, what
goes in, what comes out and which settings are safe to change, so an assistant can find its way around quickly. If yours
can work with files on your computer, open this folder with it. If it only chats, paste in the [instructions](INSTRUCTIONS.md) and the script you
are using. Then try something like:

```
Read INSTRUCTIONS.md and the notes at the top of each script. Help me turn my_hike.gpx into a printed map,
one step at a time. Check the preview with me before I print anything.
```

You can also ask for changes, such as "make the trail wider" or "the trail piece is too tight, fix it." Check its work
before you spend filament: look at the preview picture and open the files in your slicer. One caution: a GPX file can show
where and when you were, including your home if you started recording there, so think before you upload one.
