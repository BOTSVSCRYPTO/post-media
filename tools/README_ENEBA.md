# Eneba screen-capture Shorts (ViceHeatDaily)
1. Capture real eneba.com pages in the MacBook built-in browser at 430x932 (tab.page.setViewportSize), dismiss pop-ups, tab.screenshot() at scale 1. Screenshots land in /tmp/claude-tool-results/<session>/*.jpg in the cloud container.
2. Spec JSON: {"name":"ENBnn_slug","music":"tools/vhd_music_A.mp3","shots":[{"img":"cap/a.jpg","cap":"CAPTION","secs":5}, ...]} (2-3 shots, 14-18 s total). Price captions say "WHEN I CHECKED (<date>)".
3. python3 tools/eneba_render.py spec.json out  -> adds pan, caption box, @VICEHEATDAILY, #Ad, ene.ba/clip + CODE: CLIP end card, music.
4. Copy to vhd/eneba/, commit, push, wait for the Pages workflow to finish, then Metricool (IG Reel + TikTok + YouTube Short, 14:30 London, #Ad, TikTok commercialContentThirdParty true).
Rules: no AI video, no fake prices, region warning, code CLIP only via link, never show other promo codes.
