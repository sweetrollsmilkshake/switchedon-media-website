# Photos inbox

Drop product photos here (on GitHub: **Add file → Upload files**, which works from your phone too). The weekly refresh moves them onto the site every Monday morning.

1. **Name each photo after the product's id** in `data/products.json`, for example `sonos-beam-gen-2.jpg`. Use JPG, PNG or WebP. iPhone HEIC photos need converting to JPG first.
2. **Optional credit:** for a press image, add a text file with the same name, for example `sonos-beam-gen-2.txt`, containing one line such as `Photo: Sonos`. Leave it out for your own photos.

The weekly run centres each photo on a white 800×800 square, saves it to `assets/products/`, adds it to the product and clears it from this folder. If a file can't be matched to a product, it stays here and the weekly message says why.

`press-links.md` in this folder lists brand press pages the weekly run has checked, with what each brand's terms allow.

Only add photos you're allowed to use: your own photos, or manufacturer press images where the brand's terms allow it. Don't use images saved from Amazon or other shops.
