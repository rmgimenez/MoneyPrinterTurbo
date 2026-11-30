# MoneyPrinterTurbo

Local short-video production workspace for turning a topic into ready-to-post videos and publishing copy for TikTok, Kwai, YouTube Shorts, and Instagram.

## Language

### Video Production & Library

**Task**:
A single video-generation run started from a topic, which produces one or more **Final Videos** along with a shared **Script** and **SEO Description**.
_Avoid_: Job, entry, video (when referring to the whole run)

**Final Video**:
A rendered, ready-to-post video file produced by a **Task** and available for playback and download in the **Video Library**.
_Avoid_: Clip, combined video, artifact

**Video Library**:
The dedicated catalog view where **Tasks** that have at least one **Final Video** are browsed, searched, played, downloaded, and removed.
_Avoid_: History popover, task table

**Script**:
The spoken narration text generated or supplied for a **Task**.
_Avoid_: Copy, caption

**SEO Description**:
The publishing copy generated for a **Task**, composed of a short search-oriented title, a concise description with a call to action, and up to five relevant hashtags ready to paste into social platforms.
_Avoid_: Metadata, social post, caption (when referring to the whole package)

**Task Deletion**:
The permanent removal of a **Task** and all of its files (**Final Videos**, intermediate media, **Script**, and **SEO Description**) after explicit confirmation; disallowed while the **Task** is still running.
_Avoid_: Soft delete, archive, video removal (when deleting the whole run)

**Download Name**:
The human-readable, accent-free hyphenated filename shared by a **Task**'s downloadable **Final Videos** and **SEO Description** text file, derived in priority order from its **SEO Description** title, topic, or opening **Script** sentence.
_Avoid_: Raw filename, video.mp4, seo_description.txt

### Ideation

**Niche**:
The broad subject area used to steer generation of relevant **Ideas**.
_Avoid_: Category, topic (when referring to the broad subject area rather than a specific video)

**Idea**:
A candidate video concept stored before becoming a **Task**, containing a topic, an opening hook, a **Niche**, a format angle, and a status (`New` or `Used`).
_Avoid_: Prompt, draft, task

**Idea Bank**:
The persistent catalog of saved **Ideas** where new topics are generated without repeating existing **Ideas** or **Tasks**, browsed, marked as used, sent to video generation, or removed.
_Avoid_: Backlog, suggestion list
