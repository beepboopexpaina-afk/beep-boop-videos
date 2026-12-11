# Carousel generator
`python3 carousel-tool/make_carousel.py spec.json outdir` builds a 6-slide 1080x1350 carousel in the Beep Boop style.
Spec: prefix, cover{pill,l1,l2,sub}, slides[4]{icon,title,body}, closing{l1,l2}.
Icons: `text:ABC` (short text in a chip), cage, bolt, crack, shield, open/closed. Needs Pillow, numpy, opencv-python.
Put output in `carousel-<name>/` and post with Instagram create_carousel_post using raw.githubusercontent.com URLs.
