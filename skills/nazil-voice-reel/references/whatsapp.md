# Sending the reel on WhatsApp (only when Nazil asks)

Default recipient he uses: chat **"MYST"**, number **+91 92075 91611** (his own business number).
Use another contact only if he names it in chat.

1. Make a copy under 10 MB (the browser upload tool's limit; WhatsApp recompresses anyway):
   ```bash
   ffmpeg -i reel.mp4 -vf scale=720:1280 -c:v libx264 -preset slow -b:v 1100k -maxrate 1450k \
     -bufsize 2400k -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart reel_whatsapp.mp4
   ```
   (~1.1 Mbps works for 55–60 s; lower the bitrate for longer reels.)
2. Claude in Chrome: new tab → `https://web.whatsapp.com` (he's linked). If a tab is "blocked by
   Chrome", close it and open a fresh one.
3. `find` "Search or start a new chat input" → click → type the number (e.g. `92075 91611`).
   Open the chat, click the header → contact info → **confirm the number** before anything else.
   Escape to close.
4. WhatsApp only creates its video input when "Photos & videos" is chosen, and that opens a native
   file picker the agent can't use. Patch the click first (javascript_tool):
   ```js
   if(!window.__clickPatched){const o=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.type==='file'){this.setAttribute('data-claude-caught','1');if(!this.isConnected){this.style.display='none';document.body.appendChild(this);}return;}return o.call(this);};window.__clickPatched=true;}
   ```
   Then Attach → "Photos & videos"; `find` the file inputs and `file_upload` to the new one that
   accepts `video/mp4` (the other is `image/*` only).
5. Check the preview shows the right video and length, press Send. No caption unless he gives one.
6. Wait ~15–20 s and confirm the bubble shows a play icon and a sent tick. If closing the tab
   prompts "leave page?", leave it open and tell him.
