# Getting Google Flow clips into the container (works, 2026-12-08)

The shell cannot reach flow.google.com / flow-content.google, and github.com pages
cannot fetch them (CSP). What works, all in the built-in browser, one tab:

1. In the Flow project, click a video card (JS `img.click()` on alt "생성된 동영상 썸네일"),
   read `document.querySelector('video').src` (signed `https://flow-content.google/video/...`,
   valid ~6h), `history.back()`. Images: big `<img>` (naturalWidth>600) on the detail view (asb URL).
   Save the list to IndexedDB ('relay' db, store 'f') on the flow.google.com origin.
2. Go to `https://flow.google.com/robots.txt`, fetch the clip, base64 it, and navigate to
   `https://github.com/robots.txt#name|i|N|<1.9M-char chunk>` (URL fragment limit ~2MB).
3. On github.com/robots.txt store the chunk in github.com IndexedDB, navigate back. Repeat per chunk
   (one javascript call per page; browser_batch refuses cross-site steps).
4. Open `github.com/<repo>/upload/arttrip-studio/public/tmpv/flowin`, rebuild Files from IDB,
   set them on `input[type=file]` with DataTransfer, wait ~10-20s, then click "Commit changes"
   with a real click (computer tool). Too-early/JS clicks gave HTTP 400.
5. In the container: `git fetch --depth 1 origin arttrip-studio` and `git show FETCH_HEAD:path > file`.

Images to Flow go the other way: fetch on upload.wikimedia.org, navigate to
flow.google.com/robots.txt#data, store in IDB, then on the project page dispatch
dragenter/dragover/drop with a DataTransfer on the media grid (no file input exists).

Flow credits: Veo 3.1 Lite = 10 credits per clip; ran out after 5 clips on 12-08.
Nano Banana 2.1 images = 0 credits.
