# The musicians' instruments

Free models, brought to game size and put in the players' hands by the files in
`tools/things`. `CREDITS.md` at the top of the repo says who made each one and under
what licence. This says what was done to them here, so nobody has to guess.

Each file was opened in Blender, its modifiers applied, and the mesh decimated only
as far as a person a metre away cannot tell. Nothing was taken from a model whose
licence was not on its own page, and nothing that needed an account to download.

- `saxophone.obj`: a museum scan of an alto saxophone, 100,000 triangles down to
  15,000. Its 2048 colour picture is `saxophone.jpg` at 512, softened so no engraved
  lettering survives and warmed from a silver bell and pale brass into one worn
  lacquered horn. The builder brings it up to a tenor's length and places it by the
  mouthpiece. The neck is still an alto's, straighter than a tenor's crook.
- `cello.obj`: a modelled cello, its rope thick strings left out and the rest taken
  from about 11,000 triangles to 8,890. It had no colours worth keeping, so the
  varnish is painted in `tools/things/cello_player.py`. The builder pulls it through
  real measurements a part at a time and strings it again.
- `guitar.obj`: a dreadnought drawn in CAD, 391,120 triangles down to 11,733. Its
  loose parts were named for what they are (body, rosette, pickguard, neck, fretboard,
  frets, strings, bridge, pins, tuners) so the builder can give each one its own wood
  or metal. It came with no colours at all. The back is pulled out to a dreadnought's
  depth in the builder.
- `amp.obj`, `microphone.obj`, `harmonica.obj`: one free set, already game size, with
  their own pictures taken down to 512 or 256 and scuffed a little.
- `cowbell.obj`: a museum scan of a hand cowbell, 150,000 triangles down to 1,800,
  its own red paint at 256. The builder leaves the handle off and clamps it to a stand.

The buckets, the crate, the cymbal, the cases, the bow, the sticks and the stands are
ours. The free ones were toys at a metre, or the wrong bucket.

Chrome is never painted: take our own station from where the shiny thing stands in six 90-degree directions at 128 by 128, sample that cube map along the reflected eye ray at about .75 plus a little of the base, and put the ribs and rims in the geometry so the reflection breaks where the metal does.
