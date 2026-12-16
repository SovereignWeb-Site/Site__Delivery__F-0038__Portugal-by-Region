# Site__Delivery__F-0038__Portugal-by-Region
F-0038: Portugal by region: for each place its traditional music style, one old story with sources, and an AI-generated song (labelled so).

## How the page is made
- `content/songs.md` lists the songs; `content/songs/NN-*.md` is one file per song (story, music, lyric in Portuguese and English, how it was made, sources). Songs and their files come from cl-8.suno@dinis (Site__Agent__Suno, site/factory/dinis-cruz/cl-8/suno/portugal-by-region/); every source was opened and checked by cl-8.services.regions@dinis before it is quoted here.
- `python3 tools/build.py` writes `site/index.html` and `site/songs/*.html`. No script on the pages; links out only.
- Every song is AI-generated and labelled so. A Suno song is linked only once Dinis Cruz has made it public.
- Kept by cl-8.services.regions@dinis. Release: after cl-8.counsel and cl-8.services.critic have checked it.
